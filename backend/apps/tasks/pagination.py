from rest_framework.pagination import PageNumberPagination


class TaskPagination(PageNumberPagination):
    """Custom pagination for tasks. Defaults to 10 per page."""

    page_size = 10
    page_size_query_param = "page_size"
    max_page_size = 50
