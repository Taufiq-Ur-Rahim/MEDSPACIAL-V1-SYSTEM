from django.urls import path
from .views import ( commissioner_essi_dashboard,vice_commissioner_essi_dashboard,director_contribution_essi_dashboard,
                     deputy_director_contribution_essi_dashboard,assistant_director_essi_dashboard,
                     deputy_director_areas_essi_dashboard,branch_owner_dashboard,
                     owner_dashboard,co_registrar_essi_dashboard,co_contributor_essi_dashboard,)

app_name = 'analytics'

# ------------------------
# Dashboard URLs
# ------------------------
urlpatterns = [
    path('dashboard/', commissioner_essi_dashboard, name='commissioner_essi_dashboard'),
    path('vice-commissioner/dashboard/', vice_commissioner_essi_dashboard, name='vice_commissioner_essi_dashboard'),
    path('director-contribution/dashboard/', director_contribution_essi_dashboard, name='director_contribution_essi_dashboard'),
    path('deputy-director-contribution/dashboard/', deputy_director_contribution_essi_dashboard, name='deputy_director_contribution_essi_dashboard'),
    path('assistant-director/dashboard/', assistant_director_essi_dashboard, name='assistant_director_essi_dashboard'),
    path('deputy-director-areas/dashboard/', deputy_director_areas_essi_dashboard, name='deputy_director_areas_essi_dashboard'),
    path('owner/dashboard/', owner_dashboard, name='owner_essi_dashboard'),
    path('branch-owner/dashboard/', branch_owner_dashboard, name='branchowner_essi_dashboard'),
    path('co-registrar/dashboard/', co_registrar_essi_dashboard, name='co_registrar_essi_dashboard'),
    path('co-contributor/dashboard/', co_contributor_essi_dashboard, name='co_contributor_essi_dashboard'),
]

