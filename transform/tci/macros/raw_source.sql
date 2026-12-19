{% macro raw_source(table_name, feed) %}
    {%- if target.name == 'prod' -%}
        read_parquet('s3://{{ env_var("R2_BUCKET") }}/dt=*/hour=*/{{ feed }}.parquet', hive_partitioning = true)
    {%- else -%}
        {{ table_name }}
    {%- endif -%}
{% endmacro %}
