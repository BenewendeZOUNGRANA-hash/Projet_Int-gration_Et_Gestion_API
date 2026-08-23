def paginated_response(pagination, schema):
    return {
        "data": schema.dump(pagination.items, many=True),
        "meta": {
            "page": pagination.page,
            "per_page": pagination.per_page,
            "total_items": pagination.total,
            "total_pages": pagination.pages,
            "has_next": pagination.has_next,
            "has_prev": pagination.has_prev,
        },
    }


def get_pagination_args(request):
    try:
        page = max(int(request.args.get("page", 1)), 1)
    except ValueError:
        page = 1
    try:
        per_page = min(max(int(request.args.get("per_page", 10)), 1), 50)
    except ValueError:
        per_page = 10
    return page, per_page
