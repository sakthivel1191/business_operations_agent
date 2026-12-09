
from app.database import execute_query

TOOL_DESCRIPTION = {
    "name": "query_sales_db",
    "description": "Read sales information grouped by region or month using approved query templates.",
    "risk": "READ",
    "parameters": {
        "type": "object",
        "properties": {
            "month": {
                "type": "string"
            },
            "region": {
                "type": "string"
            }
        },
        "required": ["month"],
        "additionalProperties": False
    }
}


def query_sales_db(month, region=None):

    query = """
        SELECT region, SUM(total_sales) AS total_sales
        FROM sales
        WHERE month = %s
    """

    params = [month]

    if region:
        query += " AND region = %s"
        params.append(region)

    query += " GROUP BY region ORDER BY region"

    result = execute_query(query, tuple(params))

    return {
        "success": True,
        "data": [dict(row) for row in result]
    }
