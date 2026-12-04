from src.core.mixins import (
    CustomListViewMixin,
    CustomDetailViewMixin,
    CustomCreateViewMixin,
    CustomUpdateViewMixin,
    CustomDeleteViewMixin,
)


class GenericListViewMixin(CustomListViewMixin):
    permission_prefix = "organizations"


class GenericDetailViewMixin(CustomDetailViewMixin):
    permission_prefix = "organizations"


class GenericCreateViewMixin(CustomCreateViewMixin):
    permission_prefix = "organizations"


class GenericUpdateViewMixin(CustomUpdateViewMixin):
    permission_prefix = "organizations"


class GenericDeleteViewMixin(CustomDeleteViewMixin):
    permission_prefix = "organizations"