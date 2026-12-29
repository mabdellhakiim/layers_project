select p.payment_type_name, count(*) as trips,
       round(avg(f.tip_amount / nullif(f.fare_amount, 0)) * 100, 2) as avg_tip_pct
from {{ ref('fact_trips') }} f
join {{ ref('dim_payment_type') }} p using (payment_type_id)
group by p.payment_type_name
order by avg_tip_pct desc nulls last