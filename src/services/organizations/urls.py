from django.urls import path

from src.services.organization.views import DepartmentListView, DepartmentCreateView, DepartmentUpdateView, \
    DepartmentDeleteView, OrganizationListView, OrganizationDetail

app_name = 'organizations'

# -------------------------
# Department Views
# -------------------------
urlpatterns = [
    path('department/', DepartmentListView.as_view(), name='department_list'),
    path('department/create/', DepartmentCreateView.as_view(), name='department_create'),
    path('department/update/<str:pk>/', DepartmentUpdateView.as_view(), name='department_update'),
    path('department/delete/<str:pk>/', DepartmentDeleteView.as_view(), name='department_delete'),
]

urlpatterns += [
    path('organizations-list/', OrganizationListView.as_view(), name='organization_list'),
    path('organizations/<str:pk>/', OrganizationDetail.as_view(), name='organization_detail'),
]
