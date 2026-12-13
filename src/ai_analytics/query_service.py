import json
from contextlib import asynccontextmanager
from pathlib import Path

from dbt_metricflow.cli.cli_configuration import CLIConfiguration
from fastapi import FastAPI, HTTPException, Request
from metricflow.data_table.mf_table import MetricFlowDataTable
from metricflow.engine.metricflow_engine import MetricFlowEngine, MetricFlowQueryRequest
from metricflow_semantics.model.linkable_element_property import GroupByItemProperty
from pydantic import BaseModel, ConfigDict, Field


class MetricQueryRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    metrics: list[str] = Field(min_length=1)
    group_by: list[str] = Field(default_factory=list)


@asynccontextmanager
async def lifespan(app: FastAPI):
    cfg = CLIConfiguration()
    cfg.setup(
        dbt_project_path=Path("dbt").resolve(),
        dbt_profiles_path=Path(".config/dbt").resolve(),
        configure_file_logging=False,
    )

    sql_client = cfg.sql_client
    try:
        app.state.engine = cfg.mf
        app.state.available_metrics = load_available_metrics(
            Path("dbt/target/semantic_manifest.json")
        )

        yield
    finally:
        sql_client.close()


app = FastAPI(
    title="analytics_api",
    version="0.1.0",
    lifespan=lifespan,
)


def load_available_metrics(manifest_path: Path) -> set[str]:
    # 1. 读取文件，解析成字典
    manifest_dict = json.loads(manifest_path.read_text())
    # 2. 取出 metrics 列表
    metrics = manifest_dict["metrics"]
    # 3. 遍历列表，把每个指标的 name 放进集合
    metric_names = set()
    for m in metrics:
        metric_names.add(m["name"])
    # 4. 返回集合
    return metric_names


def load_available_dimensions(
    engine: MetricFlowEngine, input_metrics: list[str]
) -> set[str]:
    # 1. 调用 engine.simple_dimensions_for_metrics()
    #    metric_names 使用 input_metrics
    #    保留刚才的 without_any_property 配置
    # 2. 收集每个 dimension.dunder_name
    dimension_names = set()
    dimensions = engine.simple_dimensions_for_metrics(
        metric_names=input_metrics,
        without_any_property=(
            GroupByItemProperty.DATE_PART,
            GroupByItemProperty.LOCAL_LINKED,
            GroupByItemProperty.METRIC,
            GroupByItemProperty.ENTITY,
        ),
    )
    for dimension in dimensions:
        dimension_names.add(dimension.dunder_name)
    # 3. 返回名称集合
    return dimension_names


def validate_metric(
    available_metrics: set[str],
    input_metric: list[str],
) -> list[str]:
    unknown_metrics = []
    for metric in input_metric:
        if metric not in available_metrics:
            unknown_metrics.append(metric)
    return unknown_metrics


def validate_dimensions(
    available_dimensions: set[str],
    input_dimensions: list[str],
) -> list[str]:
    unavailable_dims = set(input_dimensions) - available_dimensions
    return list(unavailable_dims)


def explain_query(
    engine: MetricFlowEngine,
    query: MetricQueryRequest,
) -> str:
    # 1. 用 MetricFlowQueryRequest.create() 创建 mf_request
    #    将 query.metrics 和 query.group_by 映射到对应参数
    mf_request = MetricFlowQueryRequest.create(
        metric_names=query.metrics, group_by_names=query.group_by
    )
    # 2. 调用 engine.explain(mf_request)
    explain = engine.explain(mf_request)
    # 3. 暂时返回完整的结果对象
    return explain.sql_statement.sql


def validate_query(
    query: MetricQueryRequest,
    available_metrics: set[str],
    engine: MetricFlowEngine,
) -> None:
    unknown_metrics = validate_metric(available_metrics, query.metrics)
    if unknown_metrics:
        raise HTTPException(
            status_code=422,
            detail={
                "message": "Unknown metrics",
                "unknown_metrics": unknown_metrics,
            },
        )
    available_dimensions = load_available_dimensions(
        engine=engine, input_metrics=query.metrics
    )
    unavailable_dims = validate_dimensions(available_dimensions, query.group_by)
    if unavailable_dims:
        raise HTTPException(
            status_code=422,
            detail={
                "message": "Unavailable dims",
                "unavailable_dims": unavailable_dims,
            },
        )


def execute_query(engine: MetricFlowEngine, query: MetricQueryRequest):
    # 1. 使用 MetricFlowQueryRequest.create() 创建请求
    #    与 explain_query() 中的参数映射相同
    # 2. 调用 engine.query(mf_request)
    # 3. 暂时返回完整结果对象
    mf_request = MetricFlowQueryRequest.create(
        metric_names=query.metrics, group_by_names=query.group_by
    )
    result = engine.query(mf_request)
    # 3. 暂时返回完整的结果对象
    return result


def table_to_records(table: MetricFlowDataTable) -> list[dict]:
    records = []
    column_names = table.column_names
    rows = table.rows
    for row in rows:
        record = dict(zip(column_names, row, strict=True))
        records.append(record)
    return records


@app.post("/query")
def query_metrics(query: MetricQueryRequest, request: Request):
    available_metrics = request.app.state.available_metrics
    engine = request.app.state.engine
    validate_query(query, available_metrics, engine)
    result = execute_query(engine, query)
    if result.result_df is None:
        raise RuntimeError("MetricFlow returned no result table.")
    records = table_to_records(result.result_df)
    return {"rows": records}
