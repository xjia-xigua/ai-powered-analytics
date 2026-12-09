select 
    customer_id,
    upper(trim(country)) as country
from {{ source('raw', 'customers')}}

