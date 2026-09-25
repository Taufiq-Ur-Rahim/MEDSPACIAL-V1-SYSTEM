import json
from datetime import timedelta
from decimal import Decimal
from django.db.models.functions import Coalesce
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Count, Sum, Avg, Q,Case,Value,When, ExpressionWrapper, FloatField, F, DecimalField
from django.db.models.functions import ExtractMonth, ExtractYear
from django.http import HttpResponseRedirect
from django.shortcuts import render
from django.urls import reverse_lazy
from django.utils import timezone
from django.utils.timezone import now
from collections import defaultdict

from src.services.factories.models import Factory, Contractor, FactoryContractor, FactoryContribution, \
    FactoryInspection, Inspector, FactoryBranch, FactoryDocument, FactoryMember, FactoryBranchMember
from src.services.users.models import User
from src.services.workers.models import Worker, Dependent, WorkerTransfer
from src.services.appeals.models import Appeal
from src.services.benefits.models import CashBenefits, MedicalBenefits, MedicalReimbursement, MedicalUnit, BenefitType
from src.services.management.models import District, Zone, SubZone, EconomicActivity, Designation


@login_required
def commissioner_essi_dashboard(request):
    today = now().date()
    current_year = today.year
    current_month = today.month

    # ================================
    # CORE STATISTICS
    # ================================

    # Worker Statistics
    total_workers = Worker.objects.count()
    total_dependents = Dependent.objects.count()
    active_workers = Worker.objects.filter(is_active=True).count()

    # Factory Statistics
    total_factories = Factory.objects.count()
    active_factories = Factory.objects.filter(is_active=True).count()
    total_contractors = Contractor.objects.count()

    # Benefit Statistics
    cash_benefits = CashBenefits.objects.count()
    medical_benefits = MedicalBenefits.objects.count()
    medical_reimbursements = MedicalReimbursement.objects.count()
    total_benefits = cash_benefits + medical_benefits + medical_reimbursements

    # Financial Statistics
    total_cash_amount = CashBenefits.objects.aggregate(total=Sum('amount_paid'))['total'] or 0
    total_medical_amount = MedicalBenefits.objects.aggregate(total=Sum('amount_paid'))['total'] or 0
    total_reimbursement_amount = MedicalReimbursement.objects.aggregate(total=Sum('amount_paid'))['total'] or 0
    total_benefit_amount = total_cash_amount + total_medical_amount + total_reimbursement_amount

    # Current Month Benefits
    current_month_cash = CashBenefits.objects.filter(
        date__year=current_year,
        date__month=current_month
    ).aggregate(
        amount=Sum('amount_paid'),
        count=Count('id')
    )

    current_month_medical = MedicalBenefits.objects.filter(
        date__year=current_year,
        date__month=current_month
    ).aggregate(
        amount=Sum('amount_paid'),
        count=Count('id')
    )

    current_month_reimbursement = MedicalReimbursement.objects.filter(
        date__year=current_year,
        date__month=current_month
    ).aggregate(
        amount=Sum('amount_paid'),
        count=Count('id')
    )

    current_month_benefit_amount = (
            (current_month_cash['amount'] or 0) +
            (current_month_medical['amount'] or 0) +
            (current_month_reimbursement['amount'] or 0)
    )

    current_month_benefit_count = (
            (current_month_cash['count'] or 0) +
            (current_month_medical['count'] or 0) +
            (current_month_reimbursement['count'] or 0)
    )

    # ================================
    # NEW COMPREHENSIVE ANALYTICS
    # ================================

    # User Management Analytics
    total_users = User.objects.count()
    active_users = User.objects.filter(is_active=True).count()

    # Medical Infrastructure Analytics
    total_medical_units = MedicalUnit.objects.count()
    active_medical_units = MedicalUnit.objects.filter(is_active=True).count()

    # Financial Analytics
    contribution_stats_all = FactoryContribution.objects.annotate(
        fine_amount=F('total_amount_with_fine') - F('total_amount')
    ).aggregate(
        total_amount=Sum('total_amount'),
        total_fines=Sum('fine_amount')
    )
    total_contributions_amount = contribution_stats_all['total_amount'] or 0
    total_fines_amount = contribution_stats_all['total_fines'] or 0

    # Recent Activity Analytics (Last 30 days)
    thirty_days_ago = today - timedelta(days=30)
    recent_transfers = WorkerTransfer.objects.filter(transfer_date__gte=thirty_days_ago).count()
    recent_contracts = FactoryContractor.objects.filter(created_at__gte=thirty_days_ago).count()
    pending_inspections = FactoryInspection.objects.filter(status='pending').count()
    urgent_appeals = Appeal.objects.filter(appeal_status='urgent').count()

    # Management Analytics
    total_zones = Zone.objects.count()
    total_subzones = SubZone.objects.count()
    total_districts = District.objects.count()
    total_economic_activities = EconomicActivity.objects.count()
    total_designations = Designation.objects.count()

    # Factory Branch Analytics
    total_branches = FactoryBranch.objects.count()
    active_branches = FactoryBranch.objects.filter(is_active=True).count()

    # Inspector Analytics
    total_inspectors = Inspector.objects.count()
    active_inspectors = Inspector.objects.filter(is_active=True).count()

    # Benefit Type Analytics
    total_benefit_types = BenefitType.objects.count()
    active_benefit_types = BenefitType.objects.filter(is_active=True).count()

    # ================================
    # GROWTH CALCULATIONS
    # ================================

    # Previous month for comparison
    prev_month = today.replace(day=1) - timedelta(days=1)

    # Benefit growth calculation
    prev_month_cash = CashBenefits.objects.filter(
        date__year=prev_month.year,
        date__month=prev_month.month
    ).aggregate(amount=Sum('amount_paid'))['amount'] or 0

    prev_month_medical = MedicalBenefits.objects.filter(
        date__year=prev_month.year,
        date__month=prev_month.month
    ).aggregate(amount=Sum('amount_paid'))['amount'] or 0

    prev_month_reimbursement = MedicalReimbursement.objects.filter(
        date__year=prev_month.year,
        date__month=prev_month.month
    ).aggregate(amount=Sum('amount_paid'))['amount'] or 0

    prev_month_total = prev_month_cash + prev_month_medical + prev_month_reimbursement

    benefit_amount_growth = 0
    if prev_month_total > 0:
        benefit_amount_growth = ((current_month_benefit_amount - prev_month_total) / prev_month_total) * 100

    # ================================
    # MONTHLY TRENDS (Last 12 Months)
    # ================================

    monthly_labels = []
    monthly_benefit_data = []
    monthly_benefit_count_data = []

    for i in range(11, -1, -1):
        month_date = (today.replace(day=1) - timedelta(days=30 * i))
        monthly_labels.append(month_date.strftime('%b %Y'))

        # Calculate benefits for this month
        month_cash = CashBenefits.objects.filter(
            date__year=month_date.year,
            date__month=month_date.month
        ).aggregate(
            amount=Sum('amount_paid'),
            count=Count('id')
        )

        month_medical = MedicalBenefits.objects.filter(
            date__year=month_date.year,
            date__month=month_date.month
        ).aggregate(
            amount=Sum('amount_paid'),
            count=Count('id')
        )

        month_reimbursement = MedicalReimbursement.objects.filter(
            date__year=month_date.year,
            date__month=month_date.month
        ).aggregate(
            amount=Sum('amount_paid'),
            count=Count('id')
        )

        total_amount = (
                (month_cash['amount'] or 0) +
                (month_medical['amount'] or 0) +
                (month_reimbursement['amount'] or 0)
        )

        total_count = (
                (month_cash['count'] or 0) +
                (month_medical['count'] or 0) +
                (month_reimbursement['count'] or 0)
        )

        monthly_benefit_data.append(float(total_amount))
        monthly_benefit_count_data.append(total_count)

    # ================================
    # BENEFIT TYPE DISTRIBUTION
    # ================================

    benefit_type_labels = ['Cash Benefits', 'Medical Benefits', 'Medical Reimbursements']
    benefit_type_counts = [cash_benefits, medical_benefits, medical_reimbursements]
    benefit_type_amounts = [
        float(total_cash_amount),
        float(total_medical_amount),
        float(total_reimbursement_amount)
    ]

    # ================================
    # STATUS DISTRIBUTIONS
    # ================================

    # Benefit Status Distribution
    cash_status = CashBenefits.objects.values('status').annotate(count=Count('id'))
    medical_status = MedicalBenefits.objects.values('status').annotate(count=Count('id'))
    reimbursement_status = MedicalReimbursement.objects.values('status').annotate(count=Count('id'))

    # Combine status counts
    status_counts = defaultdict(int)
    for item in cash_status:
        status = item['status']
        if status:  # Only process non-None statuses
            status_counts[status] += item['count']
    for item in medical_status:
        status = item['status']
        if status:  # Only process non-None statuses
            status_counts[status] += item['count']
    for item in reimbursement_status:
        status = item['status']
        if status:  # Only process non-None statuses
            status_counts[status] += item['count']

    status_labels = []
    status_data = []
    for status, count in status_counts.items():
        if status:  # Ensure status is not None
            status_labels.append(status.title())
            status_data.append(count)

    # ================================
    # FACTORY ANALYTICS
    # ================================

    top_factories = Factory.objects.annotate(
        worker_count=Count('factory_workers')
    ).order_by('-worker_count')[:10]

    factory_labels = [factory.name for factory in top_factories]
    factory_worker_counts = [factory.worker_count for factory in top_factories]

    # ================================
    # COMPLIANCE ANALYTICS
    # ================================

    # Contribution Analytics
    contribution_stats = FactoryContribution.objects.aggregate(
        total_contributions=Count('id'),
        paid_contributions=Count('id', filter=Q(payment_status='paid')),
        total_amount=Sum('total_amount'),
        total_fines=Sum('total_amount_with_fine') - (total_amount),
        verified_contributions=Count('id', filter=Q(payment_verification='verified'))
    )

    contribution_completion_percentage = 0
    if contribution_stats['total_contributions'] > 0:
        contribution_completion_percentage = (
                                                     contribution_stats['paid_contributions'] / contribution_stats[
                                                 'total_contributions']
                                             ) * 100

    # Inspection Analytics
    inspection_stats = FactoryInspection.objects.aggregate(
        total_inspections=Count('id'),
        satisfied_inspections=Count('id', filter=Q(is_satisfied=True)),
        completed_inspections=Count('id', filter=Q(status='completed'))
    )

    inspection_satisfaction_percentage = 0
    if inspection_stats['total_inspections'] > 0:
        inspection_satisfaction_percentage = (
                                                     inspection_stats['satisfied_inspections'] / inspection_stats[
                                                 'total_inspections']
                                             ) * 100

    # Appeal Analytics
    appeal_stats = Appeal.objects.aggregate(
        total_appeals=Count('id'),
        resolved_appeals=Count('id', filter=Q(appeal_status='resolved')),
        under_review=Count('id', filter=Q(appeal_status='under_review')),
    )

    appeal_resolution_percentage = 0
    if appeal_stats['total_appeals'] > 0:
        appeal_resolution_percentage = (
                                               appeal_stats['resolved_appeals'] / appeal_stats['total_appeals']
                                       ) * 100

    # ================================
    # GEOGRAPHICAL DISTRIBUTION
    # ================================

    district_distribution = District.objects.annotate(
        factory_count=Count('factory'),
        worker_count=Count('factory__factory_workers')
    ).order_by('-factory_count')[:8]

    district_labels = [district.name for district in district_distribution]
    district_factory_counts = [district.factory_count for district in district_distribution]
    district_worker_counts = [district.worker_count for district in district_distribution]

    # ================================
    # CONTEXT PREPARATION
    # ================================

    context = {
        # Core Statistics
        'total_workers': total_workers,
        'total_dependents': total_dependents,
        'active_workers': active_workers,
        'total_factories': total_factories,
        'active_factories': active_factories,
        'total_contractors': total_contractors,
        'total_benefits': total_benefits,
        'total_benefit_amount': total_benefit_amount,
        'factory_contributions': FactoryContribution.objects.count(),

        # Current Month Stats
        'current_month_benefit_amount': current_month_benefit_amount,
        'current_month_benefit_count': current_month_benefit_count,

        # Growth Metrics
        'benefit_amount_growth': round(benefit_amount_growth, 2),

        # New Comprehensive Analytics
        'total_users': total_users,
        'active_users': active_users,
        'total_medical_units': total_medical_units,
        'active_medical_units': active_medical_units,
        'total_contributions_amount': total_contributions_amount,
        'total_fines_amount': total_fines_amount,
        'recent_transfers': recent_transfers,
        'recent_contracts': recent_contracts,
        'pending_inspections': pending_inspections,
        'urgent_appeals': urgent_appeals,
        'total_zones': total_zones,
        'total_subzones': total_subzones,
        'total_districts': total_districts,
        'total_economic_activities': total_economic_activities,
        'total_designations': total_designations,
        'total_branches': total_branches,
        'active_branches': active_branches,
        'total_inspectors': total_inspectors,
        'active_inspectors': active_inspectors,
        'total_benefit_types': total_benefit_types,
        'active_benefit_types': active_benefit_types,

        # Chart Data
        'monthly_labels': json.dumps(monthly_labels),
        'monthly_benefit_data': json.dumps(monthly_benefit_data),
        'monthly_benefit_count_data': json.dumps(monthly_benefit_count_data),

        'benefit_type_labels': json.dumps(benefit_type_labels),
        'benefit_type_counts': json.dumps(benefit_type_counts),
        'benefit_type_amounts': json.dumps(benefit_type_amounts),

        'status_labels': json.dumps(status_labels),
        'status_counts': json.dumps(status_data),

        'factory_labels': json.dumps(factory_labels),
        'factory_worker_counts': json.dumps(factory_worker_counts),

        'district_labels': json.dumps(district_labels),
        'district_factory_counts': json.dumps(district_factory_counts),
        'district_worker_counts': json.dumps(district_worker_counts),

        # Analytics
        'contribution_stats': contribution_stats,
        'contribution_completion_percentage': round(contribution_completion_percentage, 1),
        'inspection_stats': inspection_stats,
        'inspection_satisfaction_percentage': round(inspection_satisfaction_percentage, 1),
        'appeal_stats': appeal_stats,
        'appeal_resolution_percentage': round(appeal_resolution_percentage, 1),

        # Lists
        'top_factories': top_factories,
        'district_distribution': district_distribution,

        # Meta
        'current_month_name': today.strftime('%B %Y'),
        'last_updated': timezone.now(),
    }

    return render(request, 'analytics/commissioner_dashboard.html', context)


@login_required
def vice_commissioner_essi_dashboard(request):
    today = now().date()
    current_year = today.year
    current_month = today.month

    # ================================
    # CORE STATISTICS
    # ================================

    # Worker Statistics
    total_workers = Worker.objects.count()
    total_dependents = Dependent.objects.count()
    active_workers = Worker.objects.filter(is_active=True).count()

    # Factory Statistics
    total_factories = Factory.objects.count()
    active_factories = Factory.objects.filter(is_active=True).count()
    total_contractors = Contractor.objects.count()

    # Benefit Statistics
    cash_benefits = CashBenefits.objects.count()
    medical_benefits = MedicalBenefits.objects.count()
    medical_reimbursements = MedicalReimbursement.objects.count()
    total_benefits = cash_benefits + medical_benefits + medical_reimbursements

    # Financial Statistics
    total_cash_amount = CashBenefits.objects.aggregate(total=Sum('amount_paid'))['total'] or 0
    total_medical_amount = MedicalBenefits.objects.aggregate(total=Sum('amount_paid'))['total'] or 0
    total_reimbursement_amount = MedicalReimbursement.objects.aggregate(total=Sum('amount_paid'))['total'] or 0
    total_benefit_amount = total_cash_amount + total_medical_amount + total_reimbursement_amount

    # Current Month Benefits
    current_month_cash = CashBenefits.objects.filter(
        date__year=current_year,
        date__month=current_month
    ).aggregate(
        amount=Sum('amount_paid'),
        count=Count('id')
    )

    current_month_medical = MedicalBenefits.objects.filter(
        date__year=current_year,
        date__month=current_month
    ).aggregate(
        amount=Sum('amount_paid'),
        count=Count('id')
    )

    current_month_reimbursement = MedicalReimbursement.objects.filter(
        date__year=current_year,
        date__month=current_month
    ).aggregate(
        amount=Sum('amount_paid'),
        count=Count('id')
    )

    current_month_benefit_amount = (
            (current_month_cash['amount'] or 0) +
            (current_month_medical['amount'] or 0) +
            (current_month_reimbursement['amount'] or 0)
    )

    current_month_benefit_count = (
            (current_month_cash['count'] or 0) +
            (current_month_medical['count'] or 0) +
            (current_month_reimbursement['count'] or 0)
    )

    # ================================
    # NEW COMPREHENSIVE ANALYTICS
    # ================================

    # User Management Analytics
    total_users = User.objects.count()
    active_users = User.objects.filter(is_active=True).count()

    # Medical Infrastructure Analytics
    total_medical_units = MedicalUnit.objects.count()
    active_medical_units = MedicalUnit.objects.filter(is_active=True).count()

    # Financial Analytics
    contribution_stats_all = FactoryContribution.objects.annotate(
        fine_amount=F('total_amount_with_fine') - F('total_amount')
    ).aggregate(
        total_amount=Sum('total_amount'),
        total_fines=Sum('fine_amount')
    )
    total_contributions_amount = contribution_stats_all['total_amount'] or 0
    total_fines_amount = contribution_stats_all['total_fines'] or 0

    # Recent Activity Analytics (Last 30 days)
    thirty_days_ago = today - timedelta(days=30)
    recent_transfers = WorkerTransfer.objects.filter(transfer_date__gte=thirty_days_ago).count()
    recent_contracts = FactoryContractor.objects.filter(created_at__gte=thirty_days_ago).count()
    pending_inspections = FactoryInspection.objects.filter(status='pending').count()
    urgent_appeals = Appeal.objects.filter(appeal_status='urgent').count()

    # Management Analytics
    total_zones = Zone.objects.count()
    total_subzones = SubZone.objects.count()
    total_districts = District.objects.count()
    total_economic_activities = EconomicActivity.objects.count()
    total_designations = Designation.objects.count()

    # Factory Branch Analytics
    total_branches = FactoryBranch.objects.count()
    active_branches = FactoryBranch.objects.filter(is_active=True).count()

    # Inspector Analytics
    total_inspectors = Inspector.objects.count()
    active_inspectors = Inspector.objects.filter(is_active=True).count()

    # Benefit Type Analytics
    total_benefit_types = BenefitType.objects.count()
    active_benefit_types = BenefitType.objects.filter(is_active=True).count()

    # ================================
    # GROWTH CALCULATIONS
    # ================================

    # Previous month for comparison
    prev_month = today.replace(day=1) - timedelta(days=1)

    # Benefit growth calculation
    prev_month_cash = CashBenefits.objects.filter(
        date__year=prev_month.year,
        date__month=prev_month.month
    ).aggregate(amount=Sum('amount_paid'))['amount'] or 0

    prev_month_medical = MedicalBenefits.objects.filter(
        date__year=prev_month.year,
        date__month=prev_month.month
    ).aggregate(amount=Sum('amount_paid'))['amount'] or 0

    prev_month_reimbursement = MedicalReimbursement.objects.filter(
        date__year=prev_month.year,
        date__month=prev_month.month
    ).aggregate(amount=Sum('amount_paid'))['amount'] or 0

    prev_month_total = prev_month_cash + prev_month_medical + prev_month_reimbursement

    benefit_amount_growth = 0
    if prev_month_total > 0:
        benefit_amount_growth = ((current_month_benefit_amount - prev_month_total) / prev_month_total) * 100

    # ================================
    # MONTHLY TRENDS (Last 12 Months)
    # ================================

    monthly_labels = []
    monthly_benefit_data = []
    monthly_benefit_count_data = []

    for i in range(11, -1, -1):
        month_date = (today.replace(day=1) - timedelta(days=30 * i))
        monthly_labels.append(month_date.strftime('%b %Y'))

        # Calculate benefits for this month
        month_cash = CashBenefits.objects.filter(
            date__year=month_date.year,
            date__month=month_date.month
        ).aggregate(
            amount=Sum('amount_paid'),
            count=Count('id')
        )

        month_medical = MedicalBenefits.objects.filter(
            date__year=month_date.year,
            date__month=month_date.month
        ).aggregate(
            amount=Sum('amount_paid'),
            count=Count('id')
        )

        month_reimbursement = MedicalReimbursement.objects.filter(
            date__year=month_date.year,
            date__month=month_date.month
        ).aggregate(
            amount=Sum('amount_paid'),
            count=Count('id')
        )

        total_amount = (
                (month_cash['amount'] or 0) +
                (month_medical['amount'] or 0) +
                (month_reimbursement['amount'] or 0)
        )

        total_count = (
                (month_cash['count'] or 0) +
                (month_medical['count'] or 0) +
                (month_reimbursement['count'] or 0)
        )

        monthly_benefit_data.append(float(total_amount))
        monthly_benefit_count_data.append(total_count)

    # ================================
    # BENEFIT TYPE DISTRIBUTION
    # ================================

    benefit_type_labels = ['Cash Benefits', 'Medical Benefits', 'Medical Reimbursements']
    benefit_type_counts = [cash_benefits, medical_benefits, medical_reimbursements]
    benefit_type_amounts = [
        float(total_cash_amount),
        float(total_medical_amount),
        float(total_reimbursement_amount)
    ]

    # ================================
    # STATUS DISTRIBUTIONS
    # ================================

    # Benefit Status Distribution
    cash_status = CashBenefits.objects.values('status').annotate(count=Count('id'))
    medical_status = MedicalBenefits.objects.values('status').annotate(count=Count('id'))
    reimbursement_status = MedicalReimbursement.objects.values('status').annotate(count=Count('id'))

    # Combine status counts
    status_counts = defaultdict(int)
    for item in cash_status:
        status = item['status']
        if status:  # Only process non-None statuses
            status_counts[status] += item['count']
    for item in medical_status:
        status = item['status']
        if status:  # Only process non-None statuses
            status_counts[status] += item['count']
    for item in reimbursement_status:
        status = item['status']
        if status:  # Only process non-None statuses
            status_counts[status] += item['count']

    status_labels = []
    status_data = []
    for status, count in status_counts.items():
        if status:  # Ensure status is not None
            status_labels.append(status.title())
            status_data.append(count)

    # ================================
    # FACTORY ANALYTICS
    # ================================

    top_factories = Factory.objects.annotate(
        worker_count=Count('factory_workers')
    ).order_by('-worker_count')[:10]

    factory_labels = [factory.name for factory in top_factories]
    factory_worker_counts = [factory.worker_count for factory in top_factories]

    # ================================
    # COMPLIANCE ANALYTICS
    # ================================

    # Contribution Analytics
    contribution_stats = FactoryContribution.objects.aggregate(
        total_contributions=Count('id'),
        paid_contributions=Count('id', filter=Q(payment_status='paid')),
        total_amount=Sum('total_amount'),
        total_fines=Sum('total_amount_with_fine') - (total_amount),
        verified_contributions=Count('id', filter=Q(payment_verification='verified'))
    )

    contribution_completion_percentage = 0
    if contribution_stats['total_contributions'] > 0:
        contribution_completion_percentage = (
                                                     contribution_stats['paid_contributions'] / contribution_stats[
                                                 'total_contributions']
                                             ) * 100

    # Inspection Analytics
    inspection_stats = FactoryInspection.objects.aggregate(
        total_inspections=Count('id'),
        satisfied_inspections=Count('id', filter=Q(is_satisfied=True)),
        completed_inspections=Count('id', filter=Q(status='completed'))
    )

    inspection_satisfaction_percentage = 0
    if inspection_stats['total_inspections'] > 0:
        inspection_satisfaction_percentage = (
                                                     inspection_stats['satisfied_inspections'] / inspection_stats[
                                                 'total_inspections']
                                             ) * 100

    # Appeal Analytics
    appeal_stats = Appeal.objects.aggregate(
        total_appeals=Count('id'),
        resolved_appeals=Count('id', filter=Q(appeal_status='resolved')),
        under_review=Count('id', filter=Q(appeal_status='under_review')),
    )

    appeal_resolution_percentage = 0
    if appeal_stats['total_appeals'] > 0:
        appeal_resolution_percentage = (
                                               appeal_stats['resolved_appeals'] / appeal_stats['total_appeals']
                                       ) * 100

    # ================================
    # GEOGRAPHICAL DISTRIBUTION
    # ================================

    district_distribution = District.objects.annotate(
        factory_count=Count('factory'),
        worker_count=Count('factory__factory_workers')
    ).order_by('-factory_count')[:8]

    district_labels = [district.name for district in district_distribution]
    district_factory_counts = [district.factory_count for district in district_distribution]
    district_worker_counts = [district.worker_count for district in district_distribution]

    # ================================
    # CONTEXT PREPARATION
    # ================================

    context = {
        # Core Statistics
        'total_workers': total_workers,
        'total_dependents': total_dependents,
        'active_workers': active_workers,
        'total_factories': total_factories,
        'active_factories': active_factories,
        'total_contractors': total_contractors,
        'total_benefits': total_benefits,
        'total_benefit_amount': total_benefit_amount,
        'factory_contributions': FactoryContribution.objects.count(),

        # Current Month Stats
        'current_month_benefit_amount': current_month_benefit_amount,
        'current_month_benefit_count': current_month_benefit_count,

        # Growth Metrics
        'benefit_amount_growth': round(benefit_amount_growth, 2),

        # New Comprehensive Analytics
        'total_users': total_users,
        'active_users': active_users,
        'total_medical_units': total_medical_units,
        'active_medical_units': active_medical_units,
        'total_contributions_amount': total_contributions_amount,
        'total_fines_amount': total_fines_amount,
        'recent_transfers': recent_transfers,
        'recent_contracts': recent_contracts,
        'pending_inspections': pending_inspections,
        'urgent_appeals': urgent_appeals,
        'total_zones': total_zones,
        'total_subzones': total_subzones,
        'total_districts': total_districts,
        'total_economic_activities': total_economic_activities,
        'total_designations': total_designations,
        'total_branches': total_branches,
        'active_branches': active_branches,
        'total_inspectors': total_inspectors,
        'active_inspectors': active_inspectors,
        'total_benefit_types': total_benefit_types,
        'active_benefit_types': active_benefit_types,

        # Chart Data
        'monthly_labels': json.dumps(monthly_labels),
        'monthly_benefit_data': json.dumps(monthly_benefit_data),
        'monthly_benefit_count_data': json.dumps(monthly_benefit_count_data),

        'benefit_type_labels': json.dumps(benefit_type_labels),
        'benefit_type_counts': json.dumps(benefit_type_counts),
        'benefit_type_amounts': json.dumps(benefit_type_amounts),

        'status_labels': json.dumps(status_labels),
        'status_counts': json.dumps(status_data),

        'factory_labels': json.dumps(factory_labels),
        'factory_worker_counts': json.dumps(factory_worker_counts),

        'district_labels': json.dumps(district_labels),
        'district_factory_counts': json.dumps(district_factory_counts),
        'district_worker_counts': json.dumps(district_worker_counts),

        # Analytics
        'contribution_stats': contribution_stats,
        'contribution_completion_percentage': round(contribution_completion_percentage, 1),
        'inspection_stats': inspection_stats,
        'inspection_satisfaction_percentage': round(inspection_satisfaction_percentage, 1),
        'appeal_stats': appeal_stats,
        'appeal_resolution_percentage': round(appeal_resolution_percentage, 1),

        # Lists
        'top_factories': top_factories,
        'district_distribution': district_distribution,

        # Meta
        'current_month_name': today.strftime('%B %Y'),
        'last_updated': timezone.now(),
    }

    return render(request, 'analytics/vice_commissioner_dashboard.html', context)


@login_required
def director_contribution_essi_dashboard(request):
    today = now().date()
    current_year = today.year
    current_month = today.month

    # ================================
    # CORE STATISTICS
    # ================================

    # Worker Statistics
    total_workers = Worker.objects.count()
    total_dependents = Dependent.objects.count()
    active_workers = Worker.objects.filter(is_active=True).count()

    # Factory Statistics
    total_factories = Factory.objects.count()
    active_factories = Factory.objects.filter(is_active=True).count()
    total_contractors = Contractor.objects.count()

    # Benefit Statistics
    cash_benefits = CashBenefits.objects.count()
    medical_benefits = MedicalBenefits.objects.count()
    medical_reimbursements = MedicalReimbursement.objects.count()
    total_benefits = cash_benefits + medical_benefits + medical_reimbursements

    # Financial Statistics
    total_cash_amount = CashBenefits.objects.aggregate(total=Sum('amount_paid'))['total'] or 0
    total_medical_amount = MedicalBenefits.objects.aggregate(total=Sum('amount_paid'))['total'] or 0
    total_reimbursement_amount = MedicalReimbursement.objects.aggregate(total=Sum('amount_paid'))['total'] or 0
    total_benefit_amount = total_cash_amount + total_medical_amount + total_reimbursement_amount

    # Current Month Benefits
    current_month_cash = CashBenefits.objects.filter(
        date__year=current_year,
        date__month=current_month
    ).aggregate(
        amount=Sum('amount_paid'),
        count=Count('id')
    )

    current_month_medical = MedicalBenefits.objects.filter(
        date__year=current_year,
        date__month=current_month
    ).aggregate(
        amount=Sum('amount_paid'),
        count=Count('id')
    )

    current_month_reimbursement = MedicalReimbursement.objects.filter(
        date__year=current_year,
        date__month=current_month
    ).aggregate(
        amount=Sum('amount_paid'),
        count=Count('id')
    )

    current_month_benefit_amount = (
            (current_month_cash['amount'] or 0) +
            (current_month_medical['amount'] or 0) +
            (current_month_reimbursement['amount'] or 0)
    )

    current_month_benefit_count = (
            (current_month_cash['count'] or 0) +
            (current_month_medical['count'] or 0) +
            (current_month_reimbursement['count'] or 0)
    )

    # ================================
    # NEW COMPREHENSIVE ANALYTICS
    # ================================

    # User Management Analytics
    total_users = User.objects.count()
    active_users = User.objects.filter(is_active=True).count()

    # Medical Infrastructure Analytics
    total_medical_units = MedicalUnit.objects.count()
    active_medical_units = MedicalUnit.objects.filter(is_active=True).count()

    # Financial Analytics
    contribution_stats_all = FactoryContribution.objects.annotate(
        fine_amount=F('total_amount_with_fine') - F('total_amount')
    ).aggregate(
        total_amount=Sum('total_amount'),
        total_fines=Sum('fine_amount')
    )
    total_contributions_amount = contribution_stats_all['total_amount'] or 0
    total_fines_amount = contribution_stats_all['total_fines'] or 0

    # Recent Activity Analytics (Last 30 days)
    thirty_days_ago = today - timedelta(days=30)
    recent_transfers = WorkerTransfer.objects.filter(transfer_date__gte=thirty_days_ago).count()
    recent_contracts = FactoryContractor.objects.filter(created_at__gte=thirty_days_ago).count()
    pending_inspections = FactoryInspection.objects.filter(status='pending').count()
    urgent_appeals = Appeal.objects.filter(appeal_status='urgent').count()

    # Management Analytics
    total_zones = Zone.objects.count()
    total_subzones = SubZone.objects.count()
    total_districts = District.objects.count()
    total_economic_activities = EconomicActivity.objects.count()
    total_designations = Designation.objects.count()

    # Factory Branch Analytics
    total_branches = FactoryBranch.objects.count()
    active_branches = FactoryBranch.objects.filter(is_active=True).count()

    # Inspector Analytics
    total_inspectors = Inspector.objects.count()
    active_inspectors = Inspector.objects.filter(is_active=True).count()

    # Benefit Type Analytics
    total_benefit_types = BenefitType.objects.count()
    active_benefit_types = BenefitType.objects.filter(is_active=True).count()

    # ================================
    # GROWTH CALCULATIONS
    # ================================

    # Previous month for comparison
    prev_month = today.replace(day=1) - timedelta(days=1)

    # Benefit growth calculation
    prev_month_cash = CashBenefits.objects.filter(
        date__year=prev_month.year,
        date__month=prev_month.month
    ).aggregate(amount=Sum('amount_paid'))['amount'] or 0

    prev_month_medical = MedicalBenefits.objects.filter(
        date__year=prev_month.year,
        date__month=prev_month.month
    ).aggregate(amount=Sum('amount_paid'))['amount'] or 0

    prev_month_reimbursement = MedicalReimbursement.objects.filter(
        date__year=prev_month.year,
        date__month=prev_month.month
    ).aggregate(amount=Sum('amount_paid'))['amount'] or 0

    prev_month_total = prev_month_cash + prev_month_medical + prev_month_reimbursement

    benefit_amount_growth = 0
    if prev_month_total > 0:
        benefit_amount_growth = ((current_month_benefit_amount - prev_month_total) / prev_month_total) * 100

    # ================================
    # MONTHLY TRENDS (Last 12 Months)
    # ================================

    monthly_labels = []
    monthly_benefit_data = []
    monthly_benefit_count_data = []

    for i in range(11, -1, -1):
        month_date = (today.replace(day=1) - timedelta(days=30 * i))
        monthly_labels.append(month_date.strftime('%b %Y'))

        # Calculate benefits for this month
        month_cash = CashBenefits.objects.filter(
            date__year=month_date.year,
            date__month=month_date.month
        ).aggregate(
            amount=Sum('amount_paid'),
            count=Count('id')
        )

        month_medical = MedicalBenefits.objects.filter(
            date__year=month_date.year,
            date__month=month_date.month
        ).aggregate(
            amount=Sum('amount_paid'),
            count=Count('id')
        )

        month_reimbursement = MedicalReimbursement.objects.filter(
            date__year=month_date.year,
            date__month=month_date.month
        ).aggregate(
            amount=Sum('amount_paid'),
            count=Count('id')
        )

        total_amount = (
                (month_cash['amount'] or 0) +
                (month_medical['amount'] or 0) +
                (month_reimbursement['amount'] or 0)
        )

        total_count = (
                (month_cash['count'] or 0) +
                (month_medical['count'] or 0) +
                (month_reimbursement['count'] or 0)
        )

        monthly_benefit_data.append(float(total_amount))
        monthly_benefit_count_data.append(total_count)

    # ================================
    # BENEFIT TYPE DISTRIBUTION
    # ================================

    benefit_type_labels = ['Cash Benefits', 'Medical Benefits', 'Medical Reimbursements']
    benefit_type_counts = [cash_benefits, medical_benefits, medical_reimbursements]
    benefit_type_amounts = [
        float(total_cash_amount),
        float(total_medical_amount),
        float(total_reimbursement_amount)
    ]

    # ================================
    # STATUS DISTRIBUTIONS
    # ================================

    # Benefit Status Distribution
    cash_status = CashBenefits.objects.values('status').annotate(count=Count('id'))
    medical_status = MedicalBenefits.objects.values('status').annotate(count=Count('id'))
    reimbursement_status = MedicalReimbursement.objects.values('status').annotate(count=Count('id'))

    # Combine status counts
    status_counts = defaultdict(int)
    for item in cash_status:
        status = item['status']
        if status:  # Only process non-None statuses
            status_counts[status] += item['count']
    for item in medical_status:
        status = item['status']
        if status:  # Only process non-None statuses
            status_counts[status] += item['count']
    for item in reimbursement_status:
        status = item['status']
        if status:  # Only process non-None statuses
            status_counts[status] += item['count']

    status_labels = []
    status_data = []
    for status, count in status_counts.items():
        if status:  # Ensure status is not None
            status_labels.append(status.title())
            status_data.append(count)

    # ================================
    # FACTORY ANALYTICS
    # ================================

    top_factories = Factory.objects.annotate(
        worker_count=Count('factory_workers')
    ).order_by('-worker_count')[:10]

    factory_labels = [factory.name for factory in top_factories]
    factory_worker_counts = [factory.worker_count for factory in top_factories]

    # ================================
    # COMPLIANCE ANALYTICS
    # ================================

    # Contribution Analytics
    contribution_stats = FactoryContribution.objects.aggregate(
        total_contributions=Count('id'),
        paid_contributions=Count('id', filter=Q(payment_status='paid')),
        total_amount=Sum('total_amount'),
        total_fines=Sum('total_amount_with_fine') - (total_amount),
        verified_contributions=Count('id', filter=Q(payment_verification='verified'))
    )

    contribution_completion_percentage = 0
    if contribution_stats['total_contributions'] > 0:
        contribution_completion_percentage = (
                                                     contribution_stats['paid_contributions'] / contribution_stats[
                                                 'total_contributions']
                                             ) * 100

    # Inspection Analytics
    inspection_stats = FactoryInspection.objects.aggregate(
        total_inspections=Count('id'),
        satisfied_inspections=Count('id', filter=Q(is_satisfied=True)),
        completed_inspections=Count('id', filter=Q(status='completed'))
    )

    inspection_satisfaction_percentage = 0
    if inspection_stats['total_inspections'] > 0:
        inspection_satisfaction_percentage = (
                                                     inspection_stats['satisfied_inspections'] / inspection_stats[
                                                 'total_inspections']
                                             ) * 100

    # Appeal Analytics
    appeal_stats = Appeal.objects.aggregate(
        total_appeals=Count('id'),
        resolved_appeals=Count('id', filter=Q(appeal_status='resolved')),
        under_review=Count('id', filter=Q(appeal_status='under_review')),
    )

    appeal_resolution_percentage = 0
    if appeal_stats['total_appeals'] > 0:
        appeal_resolution_percentage = (
                                               appeal_stats['resolved_appeals'] / appeal_stats['total_appeals']
                                       ) * 100

    # ================================
    # GEOGRAPHICAL DISTRIBUTION
    # ================================

    district_distribution = District.objects.annotate(
        factory_count=Count('factory'),
        worker_count=Count('factory__factory_workers')
    ).order_by('-factory_count')[:8]

    district_labels = [district.name for district in district_distribution]
    district_factory_counts = [district.factory_count for district in district_distribution]
    district_worker_counts = [district.worker_count for district in district_distribution]

    # ================================
    # CONTEXT PREPARATION
    # ================================

    context = {
        # Core Statistics
        'total_workers': total_workers,
        'total_dependents': total_dependents,
        'active_workers': active_workers,
        'total_factories': total_factories,
        'active_factories': active_factories,
        'total_contractors': total_contractors,
        'total_benefits': total_benefits,
        'total_benefit_amount': total_benefit_amount,
        'factory_contributions': FactoryContribution.objects.count(),

        # Current Month Stats
        'current_month_benefit_amount': current_month_benefit_amount,
        'current_month_benefit_count': current_month_benefit_count,

        # Growth Metrics
        'benefit_amount_growth': round(benefit_amount_growth, 2),

        # New Comprehensive Analytics
        'total_users': total_users,
        'active_users': active_users,
        'total_medical_units': total_medical_units,
        'active_medical_units': active_medical_units,
        'total_contributions_amount': total_contributions_amount,
        'total_fines_amount': total_fines_amount,
        'recent_transfers': recent_transfers,
        'recent_contracts': recent_contracts,
        'pending_inspections': pending_inspections,
        'urgent_appeals': urgent_appeals,
        'total_zones': total_zones,
        'total_subzones': total_subzones,
        'total_districts': total_districts,
        'total_economic_activities': total_economic_activities,
        'total_designations': total_designations,
        'total_branches': total_branches,
        'active_branches': active_branches,
        'total_inspectors': total_inspectors,
        'active_inspectors': active_inspectors,
        'total_benefit_types': total_benefit_types,
        'active_benefit_types': active_benefit_types,

        # Chart Data
        'monthly_labels': json.dumps(monthly_labels),
        'monthly_benefit_data': json.dumps(monthly_benefit_data),
        'monthly_benefit_count_data': json.dumps(monthly_benefit_count_data),

        'benefit_type_labels': json.dumps(benefit_type_labels),
        'benefit_type_counts': json.dumps(benefit_type_counts),
        'benefit_type_amounts': json.dumps(benefit_type_amounts),

        'status_labels': json.dumps(status_labels),
        'status_counts': json.dumps(status_data),

        'factory_labels': json.dumps(factory_labels),
        'factory_worker_counts': json.dumps(factory_worker_counts),

        'district_labels': json.dumps(district_labels),
        'district_factory_counts': json.dumps(district_factory_counts),
        'district_worker_counts': json.dumps(district_worker_counts),

        # Analytics
        'contribution_stats': contribution_stats,
        'contribution_completion_percentage': round(contribution_completion_percentage, 1),
        'inspection_stats': inspection_stats,
        'inspection_satisfaction_percentage': round(inspection_satisfaction_percentage, 1),
        'appeal_stats': appeal_stats,
        'appeal_resolution_percentage': round(appeal_resolution_percentage, 1),

        # Lists
        'top_factories': top_factories,
        'district_distribution': district_distribution,

        # Meta
        'current_month_name': today.strftime('%B %Y'),
        'last_updated': timezone.now(),
    }

    return render(request, 'analytics/director_dashboard.html', context)


@login_required
def deputy_director_contribution_essi_dashboard(request):
    today = now().date()
    current_year = today.year
    current_month = today.month

    # ================================
    # CORE STATISTICS
    # ================================

    # Worker Statistics
    total_workers = Worker.objects.count()
    total_dependents = Dependent.objects.count()
    active_workers = Worker.objects.filter(is_active=True).count()

    # Factory Statistics
    total_factories = Factory.objects.count()
    active_factories = Factory.objects.filter(is_active=True).count()
    total_contractors = Contractor.objects.count()

    # Benefit Statistics
    cash_benefits = CashBenefits.objects.count()
    medical_benefits = MedicalBenefits.objects.count()
    medical_reimbursements = MedicalReimbursement.objects.count()
    total_benefits = cash_benefits + medical_benefits + medical_reimbursements

    # Financial Statistics
    total_cash_amount = CashBenefits.objects.aggregate(total=Sum('amount_paid'))['total'] or 0
    total_medical_amount = MedicalBenefits.objects.aggregate(total=Sum('amount_paid'))['total'] or 0
    total_reimbursement_amount = MedicalReimbursement.objects.aggregate(total=Sum('amount_paid'))['total'] or 0
    total_benefit_amount = total_cash_amount + total_medical_amount + total_reimbursement_amount

    # Current Month Benefits
    current_month_cash = CashBenefits.objects.filter(
        date__year=current_year,
        date__month=current_month
    ).aggregate(
        amount=Sum('amount_paid'),
        count=Count('id')
    )

    current_month_medical = MedicalBenefits.objects.filter(
        date__year=current_year,
        date__month=current_month
    ).aggregate(
        amount=Sum('amount_paid'),
        count=Count('id')
    )

    current_month_reimbursement = MedicalReimbursement.objects.filter(
        date__year=current_year,
        date__month=current_month
    ).aggregate(
        amount=Sum('amount_paid'),
        count=Count('id')
    )

    current_month_benefit_amount = (
            (current_month_cash['amount'] or 0) +
            (current_month_medical['amount'] or 0) +
            (current_month_reimbursement['amount'] or 0)
    )

    current_month_benefit_count = (
            (current_month_cash['count'] or 0) +
            (current_month_medical['count'] or 0) +
            (current_month_reimbursement['count'] or 0)
    )

    # ================================
    # NEW COMPREHENSIVE ANALYTICS
    # ================================

    # User Management Analytics
    total_users = User.objects.count()
    active_users = User.objects.filter(is_active=True).count()

    # Medical Infrastructure Analytics
    total_medical_units = MedicalUnit.objects.count()
    active_medical_units = MedicalUnit.objects.filter(is_active=True).count()

    # Financial Analytics
    contribution_stats_all = FactoryContribution.objects.annotate(
        fine_amount=F('total_amount_with_fine') - F('total_amount')
    ).aggregate(
        total_amount=Sum('total_amount'),
        total_fines=Sum('fine_amount')
    )
    total_contributions_amount = contribution_stats_all['total_amount'] or 0
    total_fines_amount = contribution_stats_all['total_fines'] or 0

    # Recent Activity Analytics (Last 30 days)
    thirty_days_ago = today - timedelta(days=30)
    recent_transfers = WorkerTransfer.objects.filter(transfer_date__gte=thirty_days_ago).count()
    recent_contracts = FactoryContractor.objects.filter(created_at__gte=thirty_days_ago).count()
    pending_inspections = FactoryInspection.objects.filter(status='pending').count()
    urgent_appeals = Appeal.objects.filter(appeal_status='urgent').count()

    # Management Analytics
    total_zones = Zone.objects.count()
    total_subzones = SubZone.objects.count()
    total_districts = District.objects.count()
    total_economic_activities = EconomicActivity.objects.count()
    total_designations = Designation.objects.count()

    # Factory Branch Analytics
    total_branches = FactoryBranch.objects.count()
    active_branches = FactoryBranch.objects.filter(is_active=True).count()

    # Inspector Analytics
    total_inspectors = Inspector.objects.count()
    active_inspectors = Inspector.objects.filter(is_active=True).count()

    # Benefit Type Analytics
    total_benefit_types = BenefitType.objects.count()
    active_benefit_types = BenefitType.objects.filter(is_active=True).count()

    # ================================
    # GROWTH CALCULATIONS
    # ================================

    # Previous month for comparison
    prev_month = today.replace(day=1) - timedelta(days=1)

    # Benefit growth calculation
    prev_month_cash = CashBenefits.objects.filter(
        date__year=prev_month.year,
        date__month=prev_month.month
    ).aggregate(amount=Sum('amount_paid'))['amount'] or 0

    prev_month_medical = MedicalBenefits.objects.filter(
        date__year=prev_month.year,
        date__month=prev_month.month
    ).aggregate(amount=Sum('amount_paid'))['amount'] or 0

    prev_month_reimbursement = MedicalReimbursement.objects.filter(
        date__year=prev_month.year,
        date__month=prev_month.month
    ).aggregate(amount=Sum('amount_paid'))['amount'] or 0

    prev_month_total = prev_month_cash + prev_month_medical + prev_month_reimbursement

    benefit_amount_growth = 0
    if prev_month_total > 0:
        benefit_amount_growth = ((current_month_benefit_amount - prev_month_total) / prev_month_total) * 100

    # ================================
    # MONTHLY TRENDS (Last 12 Months)
    # ================================

    monthly_labels = []
    monthly_benefit_data = []
    monthly_benefit_count_data = []

    for i in range(11, -1, -1):
        month_date = (today.replace(day=1) - timedelta(days=30 * i))
        monthly_labels.append(month_date.strftime('%b %Y'))

        # Calculate benefits for this month
        month_cash = CashBenefits.objects.filter(
            date__year=month_date.year,
            date__month=month_date.month
        ).aggregate(
            amount=Sum('amount_paid'),
            count=Count('id')
        )

        month_medical = MedicalBenefits.objects.filter(
            date__year=month_date.year,
            date__month=month_date.month
        ).aggregate(
            amount=Sum('amount_paid'),
            count=Count('id')
        )

        month_reimbursement = MedicalReimbursement.objects.filter(
            date__year=month_date.year,
            date__month=month_date.month
        ).aggregate(
            amount=Sum('amount_paid'),
            count=Count('id')
        )

        total_amount = (
                (month_cash['amount'] or 0) +
                (month_medical['amount'] or 0) +
                (month_reimbursement['amount'] or 0)
        )

        total_count = (
                (month_cash['count'] or 0) +
                (month_medical['count'] or 0) +
                (month_reimbursement['count'] or 0)
        )

        monthly_benefit_data.append(float(total_amount))
        monthly_benefit_count_data.append(total_count)

    # ================================
    # BENEFIT TYPE DISTRIBUTION
    # ================================

    benefit_type_labels = ['Cash Benefits', 'Medical Benefits', 'Medical Reimbursements']
    benefit_type_counts = [cash_benefits, medical_benefits, medical_reimbursements]
    benefit_type_amounts = [
        float(total_cash_amount),
        float(total_medical_amount),
        float(total_reimbursement_amount)
    ]

    # ================================
    # STATUS DISTRIBUTIONS
    # ================================

    # Benefit Status Distribution
    cash_status = CashBenefits.objects.values('status').annotate(count=Count('id'))
    medical_status = MedicalBenefits.objects.values('status').annotate(count=Count('id'))
    reimbursement_status = MedicalReimbursement.objects.values('status').annotate(count=Count('id'))

    # Combine status counts
    status_counts = defaultdict(int)
    for item in cash_status:
        status = item['status']
        if status:  # Only process non-None statuses
            status_counts[status] += item['count']
    for item in medical_status:
        status = item['status']
        if status:  # Only process non-None statuses
            status_counts[status] += item['count']
    for item in reimbursement_status:
        status = item['status']
        if status:  # Only process non-None statuses
            status_counts[status] += item['count']

    status_labels = []
    status_data = []
    for status, count in status_counts.items():
        if status:  # Ensure status is not None
            status_labels.append(status.title())
            status_data.append(count)

    # ================================
    # FACTORY ANALYTICS
    # ================================

    top_factories = Factory.objects.annotate(
        worker_count=Count('factory_workers')
    ).order_by('-worker_count')[:10]

    factory_labels = [factory.name for factory in top_factories]
    factory_worker_counts = [factory.worker_count for factory in top_factories]

    # ================================
    # COMPLIANCE ANALYTICS
    # ================================

    # Contribution Analytics
    contribution_stats = FactoryContribution.objects.aggregate(
        total_contributions=Count('id'),
        paid_contributions=Count('id', filter=Q(payment_status='paid')),
        total_amount=Sum('total_amount'),
        total_fines=Sum('total_amount_with_fine') - (total_amount),
        verified_contributions=Count('id', filter=Q(payment_verification='verified'))
    )

    contribution_completion_percentage = 0
    if contribution_stats['total_contributions'] > 0:
        contribution_completion_percentage = (
                                                     contribution_stats['paid_contributions'] / contribution_stats[
                                                 'total_contributions']
                                             ) * 100

    # Inspection Analytics
    inspection_stats = FactoryInspection.objects.aggregate(
        total_inspections=Count('id'),
        satisfied_inspections=Count('id', filter=Q(is_satisfied=True)),
        completed_inspections=Count('id', filter=Q(status='completed'))
    )

    inspection_satisfaction_percentage = 0
    if inspection_stats['total_inspections'] > 0:
        inspection_satisfaction_percentage = (
                                                     inspection_stats['satisfied_inspections'] / inspection_stats[
                                                 'total_inspections']
                                             ) * 100

    # Appeal Analytics
    appeal_stats = Appeal.objects.aggregate(
        total_appeals=Count('id'),
        resolved_appeals=Count('id', filter=Q(appeal_status='resolved')),
        under_review=Count('id', filter=Q(appeal_status='under_review')),
    )

    appeal_resolution_percentage = 0
    if appeal_stats['total_appeals'] > 0:
        appeal_resolution_percentage = (
                                               appeal_stats['resolved_appeals'] / appeal_stats['total_appeals']
                                       ) * 100

    # ================================
    # GEOGRAPHICAL DISTRIBUTION
    # ================================

    district_distribution = District.objects.annotate(
        factory_count=Count('factory'),
        worker_count=Count('factory__factory_workers')
    ).order_by('-factory_count')[:8]

    district_labels = [district.name for district in district_distribution]
    district_factory_counts = [district.factory_count for district in district_distribution]
    district_worker_counts = [district.worker_count for district in district_distribution]

    # ================================
    # CONTEXT PREPARATION
    # ================================

    context = {
        # Core Statistics
        'total_workers': total_workers,
        'total_dependents': total_dependents,
        'active_workers': active_workers,
        'total_factories': total_factories,
        'active_factories': active_factories,
        'total_contractors': total_contractors,
        'total_benefits': total_benefits,
        'total_benefit_amount': total_benefit_amount,
        'factory_contributions': FactoryContribution.objects.count(),

        # Current Month Stats
        'current_month_benefit_amount': current_month_benefit_amount,
        'current_month_benefit_count': current_month_benefit_count,

        # Growth Metrics
        'benefit_amount_growth': round(benefit_amount_growth, 2),

        # New Comprehensive Analytics
        'total_users': total_users,
        'active_users': active_users,
        'total_medical_units': total_medical_units,
        'active_medical_units': active_medical_units,
        'total_contributions_amount': total_contributions_amount,
        'total_fines_amount': total_fines_amount,
        'recent_transfers': recent_transfers,
        'recent_contracts': recent_contracts,
        'pending_inspections': pending_inspections,
        'urgent_appeals': urgent_appeals,
        'total_zones': total_zones,
        'total_subzones': total_subzones,
        'total_districts': total_districts,
        'total_economic_activities': total_economic_activities,
        'total_designations': total_designations,
        'total_branches': total_branches,
        'active_branches': active_branches,
        'total_inspectors': total_inspectors,
        'active_inspectors': active_inspectors,
        'total_benefit_types': total_benefit_types,
        'active_benefit_types': active_benefit_types,

        # Chart Data
        'monthly_labels': json.dumps(monthly_labels),
        'monthly_benefit_data': json.dumps(monthly_benefit_data),
        'monthly_benefit_count_data': json.dumps(monthly_benefit_count_data),

        'benefit_type_labels': json.dumps(benefit_type_labels),
        'benefit_type_counts': json.dumps(benefit_type_counts),
        'benefit_type_amounts': json.dumps(benefit_type_amounts),

        'status_labels': json.dumps(status_labels),
        'status_counts': json.dumps(status_data),

        'factory_labels': json.dumps(factory_labels),
        'factory_worker_counts': json.dumps(factory_worker_counts),

        'district_labels': json.dumps(district_labels),
        'district_factory_counts': json.dumps(district_factory_counts),
        'district_worker_counts': json.dumps(district_worker_counts),

        # Analytics
        'contribution_stats': contribution_stats,
        'contribution_completion_percentage': round(contribution_completion_percentage, 1),
        'inspection_stats': inspection_stats,
        'inspection_satisfaction_percentage': round(inspection_satisfaction_percentage, 1),
        'appeal_stats': appeal_stats,
        'appeal_resolution_percentage': round(appeal_resolution_percentage, 1),

        # Lists
        'top_factories': top_factories,
        'district_distribution': district_distribution,

        # Meta
        'current_month_name': today.strftime('%B %Y'),
        'last_updated': timezone.now(),
    }

    return render(request, 'analytics/deputy_director_contribution_dashboard.html', context)


@login_required
def deputy_director_areas_essi_dashboard(request):
    today = now().date()
    current_year = today.year
    current_month = today.month

    # ================================
    # CORE STATISTICS
    # ================================

    # Worker Statistics
    total_workers = Worker.objects.count()
    total_dependents = Dependent.objects.count()
    active_workers = Worker.objects.filter(is_active=True).count()

    # Factory Statistics
    total_factories = Factory.objects.count()
    active_factories = Factory.objects.filter(is_active=True).count()
    total_contractors = Contractor.objects.count()

    # Benefit Statistics
    cash_benefits = CashBenefits.objects.count()
    medical_benefits = MedicalBenefits.objects.count()
    medical_reimbursements = MedicalReimbursement.objects.count()
    total_benefits = cash_benefits + medical_benefits + medical_reimbursements

    # Financial Statistics
    total_cash_amount = CashBenefits.objects.aggregate(total=Sum('amount_paid'))['total'] or 0
    total_medical_amount = MedicalBenefits.objects.aggregate(total=Sum('amount_paid'))['total'] or 0
    total_reimbursement_amount = MedicalReimbursement.objects.aggregate(total=Sum('amount_paid'))['total'] or 0
    total_benefit_amount = total_cash_amount + total_medical_amount + total_reimbursement_amount

    # Current Month Benefits
    current_month_cash = CashBenefits.objects.filter(
        date__year=current_year,
        date__month=current_month
    ).aggregate(
        amount=Sum('amount_paid'),
        count=Count('id')
    )

    current_month_medical = MedicalBenefits.objects.filter(
        date__year=current_year,
        date__month=current_month
    ).aggregate(
        amount=Sum('amount_paid'),
        count=Count('id')
    )

    current_month_reimbursement = MedicalReimbursement.objects.filter(
        date__year=current_year,
        date__month=current_month
    ).aggregate(
        amount=Sum('amount_paid'),
        count=Count('id')
    )

    current_month_benefit_amount = (
            (current_month_cash['amount'] or 0) +
            (current_month_medical['amount'] or 0) +
            (current_month_reimbursement['amount'] or 0)
    )

    current_month_benefit_count = (
            (current_month_cash['count'] or 0) +
            (current_month_medical['count'] or 0) +
            (current_month_reimbursement['count'] or 0)
    )

    # ================================
    # NEW COMPREHENSIVE ANALYTICS
    # ================================

    # User Management Analytics
    total_users = User.objects.count()
    active_users = User.objects.filter(is_active=True).count()

    # Medical Infrastructure Analytics
    total_medical_units = MedicalUnit.objects.count()
    active_medical_units = MedicalUnit.objects.filter(is_active=True).count()

    # Financial Analytics
    contribution_stats_all = FactoryContribution.objects.annotate(
        fine_amount=F('total_amount_with_fine') - F('total_amount')
    ).aggregate(
        total_amount=Sum('total_amount'),
        total_fines=Sum('fine_amount')
    )
    total_contributions_amount = contribution_stats_all['total_amount'] or 0
    total_fines_amount = contribution_stats_all['total_fines'] or 0

    # Recent Activity Analytics (Last 30 days)
    thirty_days_ago = today - timedelta(days=30)
    recent_transfers = WorkerTransfer.objects.filter(transfer_date__gte=thirty_days_ago).count()
    recent_contracts = FactoryContractor.objects.filter(created_at__gte=thirty_days_ago).count()
    pending_inspections = FactoryInspection.objects.filter(status='pending').count()
    urgent_appeals = Appeal.objects.filter(appeal_status='urgent').count()

    # Management Analytics
    total_zones = Zone.objects.count()
    total_subzones = SubZone.objects.count()
    total_districts = District.objects.count()
    total_economic_activities = EconomicActivity.objects.count()
    total_designations = Designation.objects.count()

    # Factory Branch Analytics
    total_branches = FactoryBranch.objects.count()
    active_branches = FactoryBranch.objects.filter(is_active=True).count()

    # Inspector Analytics
    total_inspectors = Inspector.objects.count()
    active_inspectors = Inspector.objects.filter(is_active=True).count()

    # Benefit Type Analytics
    total_benefit_types = BenefitType.objects.count()
    active_benefit_types = BenefitType.objects.filter(is_active=True).count()

    # ================================
    # GROWTH CALCULATIONS
    # ================================

    # Previous month for comparison
    prev_month = today.replace(day=1) - timedelta(days=1)

    # Benefit growth calculation
    prev_month_cash = CashBenefits.objects.filter(
        date__year=prev_month.year,
        date__month=prev_month.month
    ).aggregate(amount=Sum('amount_paid'))['amount'] or 0

    prev_month_medical = MedicalBenefits.objects.filter(
        date__year=prev_month.year,
        date__month=prev_month.month
    ).aggregate(amount=Sum('amount_paid'))['amount'] or 0

    prev_month_reimbursement = MedicalReimbursement.objects.filter(
        date__year=prev_month.year,
        date__month=prev_month.month
    ).aggregate(amount=Sum('amount_paid'))['amount'] or 0

    prev_month_total = prev_month_cash + prev_month_medical + prev_month_reimbursement

    benefit_amount_growth = 0
    if prev_month_total > 0:
        benefit_amount_growth = ((current_month_benefit_amount - prev_month_total) / prev_month_total) * 100

    # ================================
    # MONTHLY TRENDS (Last 12 Months)
    # ================================

    monthly_labels = []
    monthly_benefit_data = []
    monthly_benefit_count_data = []

    for i in range(11, -1, -1):
        month_date = (today.replace(day=1) - timedelta(days=30 * i))
        monthly_labels.append(month_date.strftime('%b %Y'))

        # Calculate benefits for this month
        month_cash = CashBenefits.objects.filter(
            date__year=month_date.year,
            date__month=month_date.month
        ).aggregate(
            amount=Sum('amount_paid'),
            count=Count('id')
        )

        month_medical = MedicalBenefits.objects.filter(
            date__year=month_date.year,
            date__month=month_date.month
        ).aggregate(
            amount=Sum('amount_paid'),
            count=Count('id')
        )

        month_reimbursement = MedicalReimbursement.objects.filter(
            date__year=month_date.year,
            date__month=month_date.month
        ).aggregate(
            amount=Sum('amount_paid'),
            count=Count('id')
        )

        total_amount = (
                (month_cash['amount'] or 0) +
                (month_medical['amount'] or 0) +
                (month_reimbursement['amount'] or 0)
        )

        total_count = (
                (month_cash['count'] or 0) +
                (month_medical['count'] or 0) +
                (month_reimbursement['count'] or 0)
        )

        monthly_benefit_data.append(float(total_amount))
        monthly_benefit_count_data.append(total_count)

    # ================================
    # BENEFIT TYPE DISTRIBUTION
    # ================================

    benefit_type_labels = ['Cash Benefits', 'Medical Benefits', 'Medical Reimbursements']
    benefit_type_counts = [cash_benefits, medical_benefits, medical_reimbursements]
    benefit_type_amounts = [
        float(total_cash_amount),
        float(total_medical_amount),
        float(total_reimbursement_amount)
    ]

    # ================================
    # STATUS DISTRIBUTIONS
    # ================================

    # Benefit Status Distribution
    cash_status = CashBenefits.objects.values('status').annotate(count=Count('id'))
    medical_status = MedicalBenefits.objects.values('status').annotate(count=Count('id'))
    reimbursement_status = MedicalReimbursement.objects.values('status').annotate(count=Count('id'))

    # Combine status counts
    status_counts = defaultdict(int)
    for item in cash_status:
        status = item['status']
        if status:  # Only process non-None statuses
            status_counts[status] += item['count']
    for item in medical_status:
        status = item['status']
        if status:  # Only process non-None statuses
            status_counts[status] += item['count']
    for item in reimbursement_status:
        status = item['status']
        if status:  # Only process non-None statuses
            status_counts[status] += item['count']

    status_labels = []
    status_data = []
    for status, count in status_counts.items():
        if status:  # Ensure status is not None
            status_labels.append(status.title())
            status_data.append(count)

    # ================================
    # FACTORY ANALYTICS
    # ================================

    top_factories = Factory.objects.annotate(
        worker_count=Count('factory_workers')
    ).order_by('-worker_count')[:10]

    factory_labels = [factory.name for factory in top_factories]
    factory_worker_counts = [factory.worker_count for factory in top_factories]

    # ================================
    # COMPLIANCE ANALYTICS
    # ================================

    # Contribution Analytics
    contribution_stats = FactoryContribution.objects.aggregate(
        total_contributions=Count('id'),
        paid_contributions=Count('id', filter=Q(payment_status='paid')),
        total_amount=Sum('total_amount'),
        total_fines=Sum('total_amount_with_fine') - (total_amount),
        verified_contributions=Count('id', filter=Q(payment_verification='verified'))
    )

    contribution_completion_percentage = 0
    if contribution_stats['total_contributions'] > 0:
        contribution_completion_percentage = (
                                                     contribution_stats['paid_contributions'] / contribution_stats[
                                                 'total_contributions']
                                             ) * 100

    # Inspection Analytics
    inspection_stats = FactoryInspection.objects.aggregate(
        total_inspections=Count('id'),
        satisfied_inspections=Count('id', filter=Q(is_satisfied=True)),
        completed_inspections=Count('id', filter=Q(status='completed'))
    )

    inspection_satisfaction_percentage = 0
    if inspection_stats['total_inspections'] > 0:
        inspection_satisfaction_percentage = (
                                                     inspection_stats['satisfied_inspections'] / inspection_stats[
                                                 'total_inspections']
                                             ) * 100

    # Appeal Analytics
    appeal_stats = Appeal.objects.aggregate(
        total_appeals=Count('id'),
        resolved_appeals=Count('id', filter=Q(appeal_status='resolved')),
        under_review=Count('id', filter=Q(appeal_status='under_review')),
    )

    appeal_resolution_percentage = 0
    if appeal_stats['total_appeals'] > 0:
        appeal_resolution_percentage = (
                                               appeal_stats['resolved_appeals'] / appeal_stats['total_appeals']
                                       ) * 100

    # ================================
    # GEOGRAPHICAL DISTRIBUTION
    # ================================

    district_distribution = District.objects.annotate(
        factory_count=Count('factory'),
        worker_count=Count('factory__factory_workers')
    ).order_by('-factory_count')[:8]

    district_labels = [district.name for district in district_distribution]
    district_factory_counts = [district.factory_count for district in district_distribution]
    district_worker_counts = [district.worker_count for district in district_distribution]

    # ================================
    # CONTEXT PREPARATION
    # ================================

    context = {
        # Core Statistics
        'total_workers': total_workers,
        'total_dependents': total_dependents,
        'active_workers': active_workers,
        'total_factories': total_factories,
        'active_factories': active_factories,
        'total_contractors': total_contractors,
        'total_benefits': total_benefits,
        'total_benefit_amount': total_benefit_amount,
        'factory_contributions': FactoryContribution.objects.count(),

        # Current Month Stats
        'current_month_benefit_amount': current_month_benefit_amount,
        'current_month_benefit_count': current_month_benefit_count,

        # Growth Metrics
        'benefit_amount_growth': round(benefit_amount_growth, 2),

        # New Comprehensive Analytics
        'total_users': total_users,
        'active_users': active_users,
        'total_medical_units': total_medical_units,
        'active_medical_units': active_medical_units,
        'total_contributions_amount': total_contributions_amount,
        'total_fines_amount': total_fines_amount,
        'recent_transfers': recent_transfers,
        'recent_contracts': recent_contracts,
        'pending_inspections': pending_inspections,
        'urgent_appeals': urgent_appeals,
        'total_zones': total_zones,
        'total_subzones': total_subzones,
        'total_districts': total_districts,
        'total_economic_activities': total_economic_activities,
        'total_designations': total_designations,
        'total_branches': total_branches,
        'active_branches': active_branches,
        'total_inspectors': total_inspectors,
        'active_inspectors': active_inspectors,
        'total_benefit_types': total_benefit_types,
        'active_benefit_types': active_benefit_types,

        # Chart Data
        'monthly_labels': json.dumps(monthly_labels),
        'monthly_benefit_data': json.dumps(monthly_benefit_data),
        'monthly_benefit_count_data': json.dumps(monthly_benefit_count_data),

        'benefit_type_labels': json.dumps(benefit_type_labels),
        'benefit_type_counts': json.dumps(benefit_type_counts),
        'benefit_type_amounts': json.dumps(benefit_type_amounts),

        'status_labels': json.dumps(status_labels),
        'status_counts': json.dumps(status_data),

        'factory_labels': json.dumps(factory_labels),
        'factory_worker_counts': json.dumps(factory_worker_counts),

        'district_labels': json.dumps(district_labels),
        'district_factory_counts': json.dumps(district_factory_counts),
        'district_worker_counts': json.dumps(district_worker_counts),

        # Analytics
        'contribution_stats': contribution_stats,
        'contribution_completion_percentage': round(contribution_completion_percentage, 1),
        'inspection_stats': inspection_stats,
        'inspection_satisfaction_percentage': round(inspection_satisfaction_percentage, 1),
        'appeal_stats': appeal_stats,
        'appeal_resolution_percentage': round(appeal_resolution_percentage, 1),

        # Lists
        'top_factories': top_factories,
        'district_distribution': district_distribution,

        # Meta
        'current_month_name': today.strftime('%B %Y'),
        'last_updated': timezone.now(),
    }

    return render(request, 'analytics/deputy_director_areas_dashboard.html', context)


@login_required
def assistant_director_essi_dashboard(request):
    today = now().date()
    current_year = today.year
    current_month = today.month

    # ================================
    # CORE STATISTICS
    # ================================

    # Worker Statistics
    total_workers = Worker.objects.count()
    total_dependents = Dependent.objects.count()
    active_workers = Worker.objects.filter(is_active=True).count()

    # Factory Statistics
    total_factories = Factory.objects.count()
    active_factories = Factory.objects.filter(is_active=True).count()
    total_contractors = Contractor.objects.count()

    # Benefit Statistics
    cash_benefits = CashBenefits.objects.count()
    medical_benefits = MedicalBenefits.objects.count()
    medical_reimbursements = MedicalReimbursement.objects.count()
    total_benefits = cash_benefits + medical_benefits + medical_reimbursements

    # Financial Statistics
    total_cash_amount = CashBenefits.objects.aggregate(total=Sum('amount_paid'))['total'] or 0
    total_medical_amount = MedicalBenefits.objects.aggregate(total=Sum('amount_paid'))['total'] or 0
    total_reimbursement_amount = MedicalReimbursement.objects.aggregate(total=Sum('amount_paid'))['total'] or 0
    total_benefit_amount = total_cash_amount + total_medical_amount + total_reimbursement_amount

    # Current Month Benefits
    current_month_cash = CashBenefits.objects.filter(
        date__year=current_year,
        date__month=current_month
    ).aggregate(
        amount=Sum('amount_paid'),
        count=Count('id')
    )

    current_month_medical = MedicalBenefits.objects.filter(
        date__year=current_year,
        date__month=current_month
    ).aggregate(
        amount=Sum('amount_paid'),
        count=Count('id')
    )

    current_month_reimbursement = MedicalReimbursement.objects.filter(
        date__year=current_year,
        date__month=current_month
    ).aggregate(
        amount=Sum('amount_paid'),
        count=Count('id')
    )

    current_month_benefit_amount = (
            (current_month_cash['amount'] or 0) +
            (current_month_medical['amount'] or 0) +
            (current_month_reimbursement['amount'] or 0)
    )

    current_month_benefit_count = (
            (current_month_cash['count'] or 0) +
            (current_month_medical['count'] or 0) +
            (current_month_reimbursement['count'] or 0)
    )

    # ================================
    # NEW COMPREHENSIVE ANALYTICS
    # ================================

    # User Management Analytics
    total_users = User.objects.count()
    active_users = User.objects.filter(is_active=True).count()

    # Medical Infrastructure Analytics
    total_medical_units = MedicalUnit.objects.count()
    active_medical_units = MedicalUnit.objects.filter(is_active=True).count()

    # Financial Analytics
    contribution_stats_all = FactoryContribution.objects.annotate(
        fine_amount=F('total_amount_with_fine') - F('total_amount')
    ).aggregate(
        total_amount=Sum('total_amount'),
        total_fines=Sum('fine_amount')
    )
    total_contributions_amount = contribution_stats_all['total_amount'] or 0
    total_fines_amount = contribution_stats_all['total_fines'] or 0

    # Recent Activity Analytics (Last 30 days)
    thirty_days_ago = today - timedelta(days=30)
    recent_transfers = WorkerTransfer.objects.filter(transfer_date__gte=thirty_days_ago).count()
    recent_contracts = FactoryContractor.objects.filter(created_at__gte=thirty_days_ago).count()
    pending_inspections = FactoryInspection.objects.filter(status='pending').count()
    urgent_appeals = Appeal.objects.filter(appeal_status='urgent').count()

    # Management Analytics
    total_zones = Zone.objects.count()
    total_subzones = SubZone.objects.count()
    total_districts = District.objects.count()
    total_economic_activities = EconomicActivity.objects.count()
    total_designations = Designation.objects.count()

    # Factory Branch Analytics
    total_branches = FactoryBranch.objects.count()
    active_branches = FactoryBranch.objects.filter(is_active=True).count()

    # Inspector Analytics
    total_inspectors = Inspector.objects.count()
    active_inspectors = Inspector.objects.filter(is_active=True).count()

    # Benefit Type Analytics
    total_benefit_types = BenefitType.objects.count()
    active_benefit_types = BenefitType.objects.filter(is_active=True).count()

    # ================================
    # GROWTH CALCULATIONS
    # ================================

    # Previous month for comparison
    prev_month = today.replace(day=1) - timedelta(days=1)

    # Benefit growth calculation
    prev_month_cash = CashBenefits.objects.filter(
        date__year=prev_month.year,
        date__month=prev_month.month
    ).aggregate(amount=Sum('amount_paid'))['amount'] or 0

    prev_month_medical = MedicalBenefits.objects.filter(
        date__year=prev_month.year,
        date__month=prev_month.month
    ).aggregate(amount=Sum('amount_paid'))['amount'] or 0

    prev_month_reimbursement = MedicalReimbursement.objects.filter(
        date__year=prev_month.year,
        date__month=prev_month.month
    ).aggregate(amount=Sum('amount_paid'))['amount'] or 0

    prev_month_total = prev_month_cash + prev_month_medical + prev_month_reimbursement

    benefit_amount_growth = 0
    if prev_month_total > 0:
        benefit_amount_growth = ((current_month_benefit_amount - prev_month_total) / prev_month_total) * 100

    # ================================
    # MONTHLY TRENDS (Last 12 Months)
    # ================================

    monthly_labels = []
    monthly_benefit_data = []
    monthly_benefit_count_data = []

    for i in range(11, -1, -1):
        month_date = (today.replace(day=1) - timedelta(days=30 * i))
        monthly_labels.append(month_date.strftime('%b %Y'))

        # Calculate benefits for this month
        month_cash = CashBenefits.objects.filter(
            date__year=month_date.year,
            date__month=month_date.month
        ).aggregate(
            amount=Sum('amount_paid'),
            count=Count('id')
        )

        month_medical = MedicalBenefits.objects.filter(
            date__year=month_date.year,
            date__month=month_date.month
        ).aggregate(
            amount=Sum('amount_paid'),
            count=Count('id')
        )

        month_reimbursement = MedicalReimbursement.objects.filter(
            date__year=month_date.year,
            date__month=month_date.month
        ).aggregate(
            amount=Sum('amount_paid'),
            count=Count('id')
        )

        total_amount = (
                (month_cash['amount'] or 0) +
                (month_medical['amount'] or 0) +
                (month_reimbursement['amount'] or 0)
        )

        total_count = (
                (month_cash['count'] or 0) +
                (month_medical['count'] or 0) +
                (month_reimbursement['count'] or 0)
        )

        monthly_benefit_data.append(float(total_amount))
        monthly_benefit_count_data.append(total_count)

    # ================================
    # BENEFIT TYPE DISTRIBUTION
    # ================================

    benefit_type_labels = ['Cash Benefits', 'Medical Benefits', 'Medical Reimbursements']
    benefit_type_counts = [cash_benefits, medical_benefits, medical_reimbursements]
    benefit_type_amounts = [
        float(total_cash_amount),
        float(total_medical_amount),
        float(total_reimbursement_amount)
    ]

    # ================================
    # STATUS DISTRIBUTIONS
    # ================================

    # Benefit Status Distribution
    cash_status = CashBenefits.objects.values('status').annotate(count=Count('id'))
    medical_status = MedicalBenefits.objects.values('status').annotate(count=Count('id'))
    reimbursement_status = MedicalReimbursement.objects.values('status').annotate(count=Count('id'))

    # Combine status counts
    status_counts = defaultdict(int)
    for item in cash_status:
        status = item['status']
        if status:  # Only process non-None statuses
            status_counts[status] += item['count']
    for item in medical_status:
        status = item['status']
        if status:  # Only process non-None statuses
            status_counts[status] += item['count']
    for item in reimbursement_status:
        status = item['status']
        if status:  # Only process non-None statuses
            status_counts[status] += item['count']

    status_labels = []
    status_data = []
    for status, count in status_counts.items():
        if status:  # Ensure status is not None
            status_labels.append(status.title())
            status_data.append(count)

    # ================================
    # FACTORY ANALYTICS
    # ================================

    top_factories = Factory.objects.annotate(
        worker_count=Count('factory_workers')
    ).order_by('-worker_count')[:10]

    factory_labels = [factory.name for factory in top_factories]
    factory_worker_counts = [factory.worker_count for factory in top_factories]

    # ================================
    # COMPLIANCE ANALYTICS
    # ================================

    # Contribution Analytics
    contribution_stats = FactoryContribution.objects.aggregate(
        total_contributions=Count('id'),
        paid_contributions=Count('id', filter=Q(payment_status='paid')),
        total_amount=Sum('total_amount'),
        total_fines=Sum('total_amount_with_fine') - (total_amount),
        verified_contributions=Count('id', filter=Q(payment_verification='verified'))
    )

    contribution_completion_percentage = 0
    if contribution_stats['total_contributions'] > 0:
        contribution_completion_percentage = (
                                                     contribution_stats['paid_contributions'] / contribution_stats[
                                                 'total_contributions']
                                             ) * 100

    # Inspection Analytics
    inspection_stats = FactoryInspection.objects.aggregate(
        total_inspections=Count('id'),
        satisfied_inspections=Count('id', filter=Q(is_satisfied=True)),
        completed_inspections=Count('id', filter=Q(status='completed'))
    )

    inspection_satisfaction_percentage = 0
    if inspection_stats['total_inspections'] > 0:
        inspection_satisfaction_percentage = (
                                                     inspection_stats['satisfied_inspections'] / inspection_stats[
                                                 'total_inspections']
                                             ) * 100

    # Appeal Analytics
    appeal_stats = Appeal.objects.aggregate(
        total_appeals=Count('id'),
        resolved_appeals=Count('id', filter=Q(appeal_status='resolved')),
        under_review=Count('id', filter=Q(appeal_status='under_review')),
    )

    appeal_resolution_percentage = 0
    if appeal_stats['total_appeals'] > 0:
        appeal_resolution_percentage = (
                                               appeal_stats['resolved_appeals'] / appeal_stats['total_appeals']
                                       ) * 100

    # ================================
    # GEOGRAPHICAL DISTRIBUTION
    # ================================

    district_distribution = District.objects.annotate(
        factory_count=Count('factory'),
        worker_count=Count('factory__factory_workers')
    ).order_by('-factory_count')[:8]

    district_labels = [district.name for district in district_distribution]
    district_factory_counts = [district.factory_count for district in district_distribution]
    district_worker_counts = [district.worker_count for district in district_distribution]

    # ================================
    # CONTEXT PREPARATION
    # ================================

    context = {
        # Core Statistics
        'total_workers': total_workers,
        'total_dependents': total_dependents,
        'active_workers': active_workers,
        'total_factories': total_factories,
        'active_factories': active_factories,
        'total_contractors': total_contractors,
        'total_benefits': total_benefits,
        'total_benefit_amount': total_benefit_amount,
        'factory_contributions': FactoryContribution.objects.count(),

        # Current Month Stats
        'current_month_benefit_amount': current_month_benefit_amount,
        'current_month_benefit_count': current_month_benefit_count,

        # Growth Metrics
        'benefit_amount_growth': round(benefit_amount_growth, 2),

        # New Comprehensive Analytics
        'total_users': total_users,
        'active_users': active_users,
        'total_medical_units': total_medical_units,
        'active_medical_units': active_medical_units,
        'total_contributions_amount': total_contributions_amount,
        'total_fines_amount': total_fines_amount,
        'recent_transfers': recent_transfers,
        'recent_contracts': recent_contracts,
        'pending_inspections': pending_inspections,
        'urgent_appeals': urgent_appeals,
        'total_zones': total_zones,
        'total_subzones': total_subzones,
        'total_districts': total_districts,
        'total_economic_activities': total_economic_activities,
        'total_designations': total_designations,
        'total_branches': total_branches,
        'active_branches': active_branches,
        'total_inspectors': total_inspectors,
        'active_inspectors': active_inspectors,
        'total_benefit_types': total_benefit_types,
        'active_benefit_types': active_benefit_types,

        # Chart Data
        'monthly_labels': json.dumps(monthly_labels),
        'monthly_benefit_data': json.dumps(monthly_benefit_data),
        'monthly_benefit_count_data': json.dumps(monthly_benefit_count_data),

        'benefit_type_labels': json.dumps(benefit_type_labels),
        'benefit_type_counts': json.dumps(benefit_type_counts),
        'benefit_type_amounts': json.dumps(benefit_type_amounts),

        'status_labels': json.dumps(status_labels),
        'status_counts': json.dumps(status_data),

        'factory_labels': json.dumps(factory_labels),
        'factory_worker_counts': json.dumps(factory_worker_counts),

        'district_labels': json.dumps(district_labels),
        'district_factory_counts': json.dumps(district_factory_counts),
        'district_worker_counts': json.dumps(district_worker_counts),

        # Analytics
        'contribution_stats': contribution_stats,
        'contribution_completion_percentage': round(contribution_completion_percentage, 1),
        'inspection_stats': inspection_stats,
        'inspection_satisfaction_percentage': round(inspection_satisfaction_percentage, 1),
        'appeal_stats': appeal_stats,
        'appeal_resolution_percentage': round(appeal_resolution_percentage, 1),

        # Lists
        'top_factories': top_factories,
        'district_distribution': district_distribution,

        # Meta
        'current_month_name': today.strftime('%B %Y'),
        'last_updated': timezone.now(),
    }

    return render(request, 'analytics/assistant_director_dashboard.html', context)


@login_required
def owner_dashboard(request):
    today = now().date()
    current_year = today.year
    current_month = today.month

    # Get the factory associated with the owner
    try:
        factory_member = FactoryMember.objects.get(user=request.user, role='owner')
        user_factory = factory_member.factory
    except FactoryMember.DoesNotExist:
        user_factory = None
        messages.warning(request, "You are not associated with any factory as an owner.")
        return reverse_lazy("accounts:cross-auth")

    # ================================
    # CORE STATISTICS - FILTERED BY USER'S FACTORY
    # ================================

    # Worker Statistics (only workers from this factory)
    total_workers = Worker.objects.filter(factory=user_factory).count()
    total_dependents = Dependent.objects.filter(worker__factory=user_factory).count()
    active_workers = Worker.objects.filter(factory=user_factory, is_active=True).count()

    # Factory Statistics (only this factory)
    total_factories = 1  # Owner only has one factory
    active_factories = 1 if user_factory.is_active else 0

    # Get contractors for this factory
    factory_contractors = FactoryContractor.objects.filter(factory=user_factory)
    total_contractors = factory_contractors.count()

    # Benefit Statistics (only benefits for workers in this factory)
    cash_benefits = CashBenefits.objects.filter(worker__factory=user_factory).count()
    medical_benefits = MedicalBenefits.objects.filter(worker__factory=user_factory).count()
    medical_reimbursements = MedicalReimbursement.objects.filter(worker__factory=user_factory).count()
    total_benefits = cash_benefits + medical_benefits + medical_reimbursements

    # Financial Statistics (only for this factory's workers)
    total_cash_amount = CashBenefits.objects.filter(
        worker__factory=user_factory
    ).aggregate(total=Sum('amount_paid'))['total'] or 0

    total_medical_amount = MedicalBenefits.objects.filter(
        worker__factory=user_factory
    ).aggregate(total=Sum('amount_paid'))['total'] or 0

    total_reimbursement_amount = MedicalReimbursement.objects.filter(
        worker__factory=user_factory
    ).aggregate(total=Sum('amount_paid'))['total'] or 0

    total_benefit_amount = total_cash_amount + total_medical_amount + total_reimbursement_amount

    # Current Month Benefits (only for this factory)
    current_month_cash = CashBenefits.objects.filter(
        worker__factory=user_factory,
        date__year=current_year,
        date__month=current_month
    ).aggregate(
        amount=Sum('amount_paid'),
        count=Count('id')
    )

    current_month_medical = MedicalBenefits.objects.filter(
        worker__factory=user_factory,
        date__year=current_year,
        date__month=current_month
    ).aggregate(
        amount=Sum('amount_paid'),
        count=Count('id')
    )

    current_month_reimbursement = MedicalReimbursement.objects.filter(
        worker__factory=user_factory,
        date__year=current_year,
        date__month=current_month
    ).aggregate(
        amount=Sum('amount_paid'),
        count=Count('id')
    )

    current_month_benefit_amount = (
            (current_month_cash['amount'] or 0) +
            (current_month_medical['amount'] or 0) +
            (current_month_reimbursement['amount'] or 0)
    )

    current_month_benefit_count = (
            (current_month_cash['count'] or 0) +
            (current_month_medical['count'] or 0) +
            (current_month_reimbursement['count'] or 0)
    )

    # Other Statistics (filtered by factory)
    total_appeals = Appeal.objects.filter(factory=user_factory).count()
    total_inspections = FactoryInspection.objects.filter(factory=user_factory).count()
    factory_contributions = FactoryContribution.objects.filter(factory=user_factory).count()

    # ================================
    # GROWTH CALCULATIONS - FILTERED BY FACTORY
    # ================================

    # Previous month for comparison
    prev_month = today.replace(day=1) - timedelta(days=1)

    # Benefit growth calculation for this factory
    prev_month_cash = CashBenefits.objects.filter(
        worker__factory=user_factory,
        date__year=prev_month.year,
        date__month=prev_month.month
    ).aggregate(amount=Sum('amount_paid'))['amount'] or 0

    prev_month_medical = MedicalBenefits.objects.filter(
        worker__factory=user_factory,
        date__year=prev_month.year,
        date__month=prev_month.month
    ).aggregate(amount=Sum('amount_paid'))['amount'] or 0

    prev_month_reimbursement = MedicalReimbursement.objects.filter(
        worker__factory=user_factory,
        date__year=prev_month.year,
        date__month=prev_month.month
    ).aggregate(amount=Sum('amount_paid'))['amount'] or 0

    prev_month_total = prev_month_cash + prev_month_medical + prev_month_reimbursement

    benefit_amount_growth = 0
    if prev_month_total > 0:
        benefit_amount_growth = ((current_month_benefit_amount - prev_month_total) / prev_month_total) * 100

    # ================================
    # COMPLIANCE ANALYTICS - FILTERED BY FACTORY
    # ================================

    # Contribution Analytics for this factory - FIXED VERSION
    contribution_queryset = FactoryContribution.objects.filter(
        factory=user_factory
    ).annotate(
        fine_amount=ExpressionWrapper(
            F('total_amount_with_fine') - F('total_amount'),
            output_field=DecimalField(max_digits=12, decimal_places=2)
        )
    )

    contribution_stats = contribution_queryset.aggregate(
        total_contributions=Count('id'),
        paid_contributions=Count('id', filter=Q(payment_status='paid')),
        total_amount=Coalesce(Sum('total_amount'), 0,output_field=FloatField()),
        total_fines=Coalesce(Sum('fine_amount'), 0,output_field=FloatField()),
        verified_contributions=Count('id', filter=Q(payment_verification='verified'))
    )

    contribution_completion_percentage = 0
    if contribution_stats['total_contributions'] > 0:
        contribution_completion_percentage = (contribution_stats['paid_contributions'] / contribution_stats['total_contributions']) * 100

    # Inspection Analytics for this factory
    inspection_stats = FactoryInspection.objects.filter(
        factory=user_factory
    ).aggregate(
        total_inspections=Count('id'),
        satisfied_inspections=Count('id', filter=Q(is_satisfied=True)),
        completed_inspections=Count('id', filter=Q(status='completed'))
    )

    inspection_satisfaction_percentage = 0
    if inspection_stats['total_inspections'] > 0:
        inspection_satisfaction_percentage = (inspection_stats['satisfied_inspections'] / inspection_stats['total_inspections'] ) * 100

    # Appeal Analytics for this factory
    appeal_stats = Appeal.objects.filter(
        factory=user_factory
    ).aggregate(
        total_appeals=Count('id'),
        resolved_appeals=Count('id', filter=Q(appeal_status='resolved')),
        under_review=Count('id', filter=Q(appeal_status='under_review')),
    )

    appeal_resolution_percentage = 0
    if appeal_stats['total_appeals'] > 0:
        appeal_resolution_percentage = (appeal_stats['resolved_appeals'] / appeal_stats['total_appeals']) * 100

    # ================================
    # MONTHLY TRENDS (Last 12 Months) - FILTERED BY FACTORY
    # ================================

    monthly_labels = []
    monthly_benefit_data = []
    monthly_benefit_count_data = []

    for i in range(11, -1, -1):
        month_date = (today.replace(day=1) - timedelta(days=30 * i))
        monthly_labels.append(month_date.strftime('%b %Y'))

        # Calculate benefits for this month for this factory
        month_cash = CashBenefits.objects.filter(
            worker__factory=user_factory,
            date__year=month_date.year,
            date__month=month_date.month
        ).aggregate(
            amount=Sum('amount_paid'),
            count=Count('id')
        )

        month_medical = MedicalBenefits.objects.filter(
            worker__factory=user_factory,
            date__year=month_date.year,
            date__month=month_date.month
        ).aggregate(
            amount=Sum('amount_paid'),
            count=Count('id')
        )

        month_reimbursement = MedicalReimbursement.objects.filter(
            worker__factory=user_factory,
            date__year=month_date.year,
            date__month=month_date.month
        ).aggregate(
            amount=Sum('amount_paid'),
            count=Count('id')
        )

        total_amount = (
                (month_cash['amount'] or 0) +
                (month_medical['amount'] or 0) +
                (month_reimbursement['amount'] or 0)
        )

        total_count = (
                (month_cash['count'] or 0) +
                (month_medical['count'] or 0) +
                (month_reimbursement['count'] or 0)
        )

        monthly_benefit_data.append(float(total_amount))
        monthly_benefit_count_data.append(total_count)

    # ================================
    # BENEFIT TYPE DISTRIBUTION - FILTERED BY FACTORY
    # ================================

    benefit_type_labels = ['Cash Benefits', 'Medical Benefits', 'Medical Reimbursements']
    benefit_type_counts = [cash_benefits, medical_benefits, medical_reimbursements]
    benefit_type_amounts = [
        float(total_cash_amount),
        float(total_medical_amount),
        float(total_reimbursement_amount)
    ]

    # ================================
    # STATUS DISTRIBUTIONS - FILTERED BY FACTORY
    # ================================

    # Benefit Status Distribution for this factory
    cash_status = CashBenefits.objects.filter(
        worker__factory=user_factory
    ).values('status').annotate(count=Count('id'))

    medical_status = MedicalBenefits.objects.filter(
        worker__factory=user_factory
    ).values('status').annotate(count=Count('id'))

    reimbursement_status = MedicalReimbursement.objects.filter(
        worker__factory=user_factory
    ).values('status').annotate(count=Count('id'))

    # Combine status counts
    status_counts = defaultdict(int)
    for item in cash_status:
        status = item['status']
        if status:
            status_counts[status] += item['count']
    for item in medical_status:
        status = item['status']
        if status:
            status_counts[status] += item['count']
    for item in reimbursement_status:
        status = item['status']
        if status:
            status_counts[status] += item['count']

    status_labels = []
    status_data = []
    for status, count in status_counts.items():
        if status:
            status_labels.append(status.title())
            status_data.append(count)

    # ================================
    # FACTORY ANALYTICS - SPECIFIC TO USER'S FACTORY
    # ================================

    # For owner, show their factory details
    factory_labels = [user_factory.name]
    factory_worker_counts = [user_factory.total_workers]

    # ================================
    # RECENT DATA - FILTERED BY FACTORY
    # ================================

    # Recent benefits for this factory
    recent_cash_benefits = CashBenefits.objects.filter(
        worker__factory=user_factory
    ).select_related('worker', 'factory').order_by('-created_at')[:5]

    recent_medical_benefits = MedicalBenefits.objects.filter(
        worker__factory=user_factory
    ).select_related('worker', 'factory').order_by('-created_at')[:5]

    recent_reimbursements = MedicalReimbursement.objects.filter(
        worker__factory=user_factory
    ).select_related('worker', 'factory').order_by('-created_at')[:5]

    # Combine recent benefits
    recent_benefits = list(recent_cash_benefits) + list(recent_medical_benefits) + list(recent_reimbursements)
    recent_benefits.sort(key=lambda x: x.created_at, reverse=True)
    recent_benefits = recent_benefits[:10]

    # Recent inspections for this factory
    recent_inspections = FactoryInspection.objects.filter(
        factory=user_factory
    ).select_related('factory', 'inspector').order_by('-inspection_date')[:10]

    # ================================
    # CONTEXT PREPARATION
    # ================================

    context = {
        # User's Factory Information
        'user_factory': user_factory,

        # Core Statistics
        'total_workers': total_workers,
        'total_dependents': total_dependents,
        'active_workers': active_workers,
        'total_factories': total_factories,
        'active_factories': active_factories,
        'total_contractors': total_contractors,
        'total_benefits': total_benefits,
        'total_benefit_amount': total_benefit_amount,
        'total_appeals': total_appeals,
        'total_inspections': total_inspections,
        'factory_contributions': factory_contributions,

        # Current Month Stats
        'current_month_benefit_amount': current_month_benefit_amount,
        'current_month_benefit_count': current_month_benefit_count,

        # Growth Metrics
        'benefit_amount_growth': round(benefit_amount_growth, 2),

        # Chart Data
        'monthly_labels': json.dumps(monthly_labels),
        'monthly_benefit_data': json.dumps(monthly_benefit_data),
        'monthly_benefit_count_data': json.dumps(monthly_benefit_count_data),

        'benefit_type_labels': json.dumps(benefit_type_labels),
        'benefit_type_counts': json.dumps(benefit_type_counts),
        'benefit_type_amounts': json.dumps(benefit_type_amounts),

        'status_labels': json.dumps(status_labels),
        'status_counts': json.dumps(status_data),

        'factory_labels': json.dumps(factory_labels),
        'factory_worker_counts': json.dumps(factory_worker_counts),

        # Analytics
        'contribution_stats': contribution_stats,
        'contribution_completion_percentage': round(contribution_completion_percentage, 1),
        'inspection_stats': inspection_stats,
        'inspection_satisfaction_percentage': round(inspection_satisfaction_percentage, 1),
        'appeal_stats': appeal_stats,
        'appeal_resolution_percentage': round(appeal_resolution_percentage, 1),

        # Lists
        'recent_benefits': recent_benefits,
        'recent_inspections': recent_inspections,

        # Meta
        'current_month_name': today.strftime('%B %Y'),
        'last_updated': timezone.now(),
        'dashboard_type': 'owner',
    }

    return render(request, 'analytics/owner_dashboard.html', context)


@login_required
def branch_owner_dashboard(request):
    today = now().date()
    current_year = today.year
    current_month = today.month

    # Get the factory branch associated with the branch owner
    try:
        branch_member = FactoryBranchMember.objects.get(user=request.user, role='branch_owner')
        user_factory_branch = branch_member.factory_branch
        user_factory = branch_member.factory
    except FactoryBranchMember.DoesNotExist:
        # If user is not a branch owner, redirect or show empty dashboard
        user_factory_branch = None
        user_factory = None
        messages.warning(request, "You are not associated with any factory branch as a branch owner.")
        return render(request, 'analytics/owner_dashboard.html', {})

    # ================================
    # CORE STATISTICS - FILTERED BY USER'S FACTORY BRANCH
    # ================================

    # Worker Statistics (only workers from this factory branch)
    total_workers = Worker.objects.filter(factory_branch=user_factory_branch).count()
    total_dependents = Dependent.objects.filter(worker__factory_branch=user_factory_branch).count()
    active_workers = Worker.objects.filter(factory_branch=user_factory_branch, is_active=True).count()

    # Factory Statistics (only this branch)
    total_factories = 1  # Branch owner only has one branch
    active_factories = 1 if user_factory_branch.is_active else 0

    # Get contractors for this factory branch
    factory_contractors = FactoryContractor.objects.filter(factory=user_factory, factory_branch=user_factory_branch)
    total_contractors = factory_contractors.count()

    # Benefit Statistics (only benefits for workers in this factory branch)
    cash_benefits = CashBenefits.objects.filter(worker__factory_branch=user_factory_branch).count()
    medical_benefits = MedicalBenefits.objects.filter(worker__factory_branch=user_factory_branch).count()
    medical_reimbursements = MedicalReimbursement.objects.filter(worker__factory_branch=user_factory_branch).count()
    total_benefits = cash_benefits + medical_benefits + medical_reimbursements

    # Financial Statistics (only for this factory branch's workers)
    total_cash_amount = CashBenefits.objects.filter(
        worker__factory_branch=user_factory_branch
    ).aggregate(total=Sum('amount_paid'))['total'] or 0

    total_medical_amount = MedicalBenefits.objects.filter(
        worker__factory_branch=user_factory_branch
    ).aggregate(total=Sum('amount_paid'))['total'] or 0

    total_reimbursement_amount = MedicalReimbursement.objects.filter(
        worker__factory_branch=user_factory_branch
    ).aggregate(total=Sum('amount_paid'))['total'] or 0

    total_benefit_amount = total_cash_amount + total_medical_amount + total_reimbursement_amount

    # Current Month Benefits (only for this factory branch)
    current_month_cash = CashBenefits.objects.filter(
        worker__factory_branch=user_factory_branch,
        date__year=current_year,
        date__month=current_month
    ).aggregate(
        amount=Sum('amount_paid'),
        count=Count('id')
    )

    current_month_medical = MedicalBenefits.objects.filter(
        worker__factory_branch=user_factory_branch,
        date__year=current_year,
        date__month=current_month
    ).aggregate(
        amount=Sum('amount_paid'),
        count=Count('id')
    )

    current_month_reimbursement = MedicalReimbursement.objects.filter(
        worker__factory_branch=user_factory_branch,
        date__year=current_year,
        date__month=current_month
    ).aggregate(
        amount=Sum('amount_paid'),
        count=Count('id')
    )

    current_month_benefit_amount = (
            (current_month_cash['amount'] or 0) +
            (current_month_medical['amount'] or 0) +
            (current_month_reimbursement['amount'] or 0)
    )

    current_month_benefit_count = (
            (current_month_cash['count'] or 0) +
            (current_month_medical['count'] or 0) +
            (current_month_reimbursement['count'] or 0)
    )

    # Other Statistics (filtered by factory branch)
    total_appeals = Appeal.objects.filter(factory=user_factory, factory_branch=user_factory_branch).count()
    total_inspections = FactoryInspection.objects.filter(factory=user_factory,
                                                         factory_branch=user_factory_branch).count()
    factory_contributions = FactoryContribution.objects.filter(factory=user_factory,
                                                               factory_branch=user_factory_branch).count()

    # ================================
    # GROWTH CALCULATIONS - FILTERED BY FACTORY BRANCH
    # ================================

    # Previous month for comparison
    prev_month = today.replace(day=1) - timedelta(days=1)

    # Benefit growth calculation for this factory branch
    prev_month_cash = CashBenefits.objects.filter(
        worker__factory_branch=user_factory_branch,
        date__year=prev_month.year,
        date__month=prev_month.month
    ).aggregate(amount=Sum('amount_paid'))['amount'] or 0

    prev_month_medical = MedicalBenefits.objects.filter(
        worker__factory_branch=user_factory_branch,
        date__year=prev_month.year,
        date__month=prev_month.month
    ).aggregate(amount=Sum('amount_paid'))['amount'] or 0

    prev_month_reimbursement = MedicalReimbursement.objects.filter(
        worker__factory_branch=user_factory_branch,
        date__year=prev_month.year,
        date__month=prev_month.month
    ).aggregate(amount=Sum('amount_paid'))['amount'] or 0

    prev_month_total = prev_month_cash + prev_month_medical + prev_month_reimbursement

    benefit_amount_growth = 0
    if prev_month_total > 0:
        benefit_amount_growth = ((current_month_benefit_amount - prev_month_total) / prev_month_total) * 100

    # ================================
    # MONTHLY TRENDS (Last 12 Months) - FILTERED BY FACTORY BRANCH
    # ================================

    monthly_labels = []
    monthly_benefit_data = []
    monthly_benefit_count_data = []

    for i in range(11, -1, -1):
        month_date = (today.replace(day=1) - timedelta(days=30 * i))
        monthly_labels.append(month_date.strftime('%b %Y'))

        # Calculate benefits for this month for this factory branch
        month_cash = CashBenefits.objects.filter(
            worker__factory_branch=user_factory_branch,
            date__year=month_date.year,
            date__month=month_date.month
        ).aggregate(
            amount=Sum('amount_paid'),
            count=Count('id')
        )

        month_medical = MedicalBenefits.objects.filter(
            worker__factory_branch=user_factory_branch,
            date__year=month_date.year,
            date__month=month_date.month
        ).aggregate(
            amount=Sum('amount_paid'),
            count=Count('id')
        )

        month_reimbursement = MedicalReimbursement.objects.filter(
            worker__factory_branch=user_factory_branch,
            date__year=month_date.year,
            date__month=month_date.month
        ).aggregate(
            amount=Sum('amount_paid'),
            count=Count('id')
        )

        total_amount = (
                (month_cash['amount'] or 0) +
                (month_medical['amount'] or 0) +
                (month_reimbursement['amount'] or 0)
        )

        total_count = (
                (month_cash['count'] or 0) +
                (month_medical['count'] or 0) +
                (month_reimbursement['count'] or 0)
        )

        monthly_benefit_data.append(float(total_amount))
        monthly_benefit_count_data.append(total_count)

    # ================================
    # BENEFIT TYPE DISTRIBUTION - FILTERED BY FACTORY BRANCH
    # ================================

    benefit_type_labels = ['Cash Benefits', 'Medical Benefits', 'Medical Reimbursements']
    benefit_type_counts = [cash_benefits, medical_benefits, medical_reimbursements]
    benefit_type_amounts = [
        float(total_cash_amount),
        float(total_medical_amount),
        float(total_reimbursement_amount)
    ]

    # ================================
    # STATUS DISTRIBUTIONS - FILTERED BY FACTORY BRANCH
    # ================================

    # Benefit Status Distribution for this factory branch
    cash_status = CashBenefits.objects.filter(
        worker__factory_branch=user_factory_branch
    ).values('status').annotate(count=Count('id'))

    medical_status = MedicalBenefits.objects.filter(
        worker__factory_branch=user_factory_branch
    ).values('status').annotate(count=Count('id'))

    reimbursement_status = MedicalReimbursement.objects.filter(
        worker__factory_branch=user_factory_branch
    ).values('status').annotate(count=Count('id'))

    # Combine status counts
    status_counts = defaultdict(int)
    for item in cash_status:
        status = item['status']
        if status:
            status_counts[status] += item['count']
    for item in medical_status:
        status = item['status']
        if status:
            status_counts[status] += item['count']
    for item in reimbursement_status:
        status = item['status']
        if status:
            status_counts[status] += item['count']

    status_labels = []
    status_data = []
    for status, count in status_counts.items():
        if status:
            status_labels.append(status.title())
            status_data.append(count)

    # ================================
    # FACTORY ANALYTICS - SPECIFIC TO USER'S FACTORY BRANCH
    # ================================

    # For branch owner, show their factory branch details
    factory_labels = [user_factory_branch.name]
    factory_worker_counts = [user_factory_branch.total_workers]

    # ================================
    # COMPLIANCE ANALYTICS - FILTERED BY FACTORY BRANCH
    # ================================

    # Contribution Analytics for this factory branch
    contribution_queryset = FactoryContribution.objects.filter(
        factory=user_factory,
        factory_branch=user_factory_branch
    ).annotate(
        fine_amount=ExpressionWrapper(
            F('total_amount_with_fine') - F('total_amount'),
            output_field=DecimalField(max_digits=12, decimal_places=2)
        )
    )

    contribution_stats = contribution_queryset.aggregate(
        total_contributions=Count('id'),
        paid_contributions=Count('id', filter=Q(payment_status='paid')),
        total_amount=Coalesce(Sum('total_amount'), 0,output_field=FloatField()),
        total_fines=Coalesce(Sum('fine_amount'), 0,output_field=FloatField()),
        verified_contributions=Count('id', filter=Q(payment_verification='verified'))
    )

    contribution_completion_percentage = 0
    if contribution_stats['total_contributions'] > 0:
        contribution_completion_percentage = (contribution_stats['paid_contributions'] / contribution_stats['total_contributions']) * 100

    # Inspection Analytics for this factory branch
    inspection_stats = FactoryInspection.objects.filter(
        factory=user_factory,
        factory_branch=user_factory_branch
    ).aggregate(
        total_inspections=Count('id'),
        satisfied_inspections=Count('id', filter=Q(is_satisfied=True)),
        completed_inspections=Count('id', filter=Q(status='completed'))
    )

    inspection_satisfaction_percentage = 0
    if inspection_stats['total_inspections'] > 0:
        inspection_satisfaction_percentage = (inspection_stats['satisfied_inspections'] / inspection_stats['total_inspections']) * 100

    # Appeal Analytics for this factory branch
    appeal_stats = Appeal.objects.filter(
        factory=user_factory,
        factory_branch=user_factory_branch
    ).aggregate(
        total_appeals=Count('id'),
        resolved_appeals=Count('id', filter=Q(appeal_status='resolved')),
        under_review=Count('id', filter=Q(appeal_status='under_review')),
    )

    appeal_resolution_percentage = 0
    if appeal_stats['total_appeals'] > 0:
        appeal_resolution_percentage = (appeal_stats['resolved_appeals'] / appeal_stats['total_appeals']) * 100

    # ================================
    # RECENT DATA - FILTERED BY FACTORY BRANCH
    # ================================

    # Recent benefits for this factory branch
    recent_cash_benefits = CashBenefits.objects.filter(
        worker__factory_branch=user_factory_branch
    ).select_related('worker', 'factory').order_by('-created_at')[:5]

    recent_medical_benefits = MedicalBenefits.objects.filter(
        worker__factory_branch=user_factory_branch
    ).select_related('worker', 'factory').order_by('-created_at')[:5]

    recent_reimbursements = MedicalReimbursement.objects.filter(
        worker__factory_branch=user_factory_branch
    ).select_related('worker', 'factory').order_by('-created_at')[:5]

    # Combine recent benefits
    recent_benefits = list(recent_cash_benefits) + list(recent_medical_benefits) + list(recent_reimbursements)
    recent_benefits.sort(key=lambda x: x.created_at, reverse=True)
    recent_benefits = recent_benefits[:10]

    # Recent inspections for this factory branch
    recent_inspections = FactoryInspection.objects.filter(
        factory=user_factory,
        factory_branch=user_factory_branch
    ).select_related('factory', 'inspector').order_by('-inspection_date')[:10]

    # ================================
    # CONTEXT PREPARATION
    # ================================

    context = {
        # User's Factory Branch Information
        'user_factory': user_factory,
        'user_factory_branch': user_factory_branch,

        # Core Statistics
        'total_workers': total_workers,
        'total_dependents': total_dependents,
        'active_workers': active_workers,
        'total_factories': total_factories,
        'active_factories': active_factories,
        'total_contractors': total_contractors,
        'total_benefits': total_benefits,
        'total_benefit_amount': total_benefit_amount,
        'total_appeals': total_appeals,
        'total_inspections': total_inspections,
        'factory_contributions': factory_contributions,

        # Current Month Stats
        'current_month_benefit_amount': current_month_benefit_amount,
        'current_month_benefit_count': current_month_benefit_count,

        # Growth Metrics
        'benefit_amount_growth': round(benefit_amount_growth, 2),

        # Chart Data
        'monthly_labels': json.dumps(monthly_labels),
        'monthly_benefit_data': json.dumps(monthly_benefit_data),
        'monthly_benefit_count_data': json.dumps(monthly_benefit_count_data),

        'benefit_type_labels': json.dumps(benefit_type_labels),
        'benefit_type_counts': json.dumps(benefit_type_counts),
        'benefit_type_amounts': json.dumps(benefit_type_amounts),

        'status_labels': json.dumps(status_labels),
        'status_counts': json.dumps(status_data),

        'factory_labels': json.dumps(factory_labels),
        'factory_worker_counts': json.dumps(factory_worker_counts),

        # Analytics
        'contribution_stats': contribution_stats,
        'contribution_completion_percentage': round(contribution_completion_percentage, 1),
        'inspection_stats': inspection_stats,
        'inspection_satisfaction_percentage': round(inspection_satisfaction_percentage, 1),
        'appeal_stats': appeal_stats,
        'appeal_resolution_percentage': round(appeal_resolution_percentage, 1),

        # Lists
        'recent_benefits': recent_benefits,
        'recent_inspections': recent_inspections,

        # Meta
        'current_month_name': today.strftime('%B %Y'),
        'last_updated': timezone.now(),
        'dashboard_type': 'branch_owner',
    }

    return render(request, 'analytics/owner_dashboard.html', context)


@login_required
def co_registrar_essi_dashboard(request):
    today = now().date()
    current_year = today.year
    current_month = today.month

    # ================================
    # CORE STATISTICS
    # ================================

    # Worker Statistics
    total_workers = Worker.objects.count()
    total_dependents = Dependent.objects.count()
    active_workers = Worker.objects.filter(is_active=True).count()

    # Factory Statistics
    total_factories = Factory.objects.count()
    active_factories = Factory.objects.filter(is_active=True).count()
    total_contractors = Contractor.objects.count()

    # Benefit Statistics
    cash_benefits = CashBenefits.objects.count()
    medical_benefits = MedicalBenefits.objects.count()
    medical_reimbursements = MedicalReimbursement.objects.count()
    total_benefits = cash_benefits + medical_benefits + medical_reimbursements

    # Financial Statistics
    total_cash_amount = CashBenefits.objects.aggregate(total=Sum('amount_paid'))['total'] or 0
    total_medical_amount = MedicalBenefits.objects.aggregate(total=Sum('amount_paid'))['total'] or 0
    total_reimbursement_amount = MedicalReimbursement.objects.aggregate(total=Sum('amount_paid'))['total'] or 0
    total_benefit_amount = total_cash_amount + total_medical_amount + total_reimbursement_amount

    # Current Month Benefits
    current_month_cash = CashBenefits.objects.filter(
        date__year=current_year,
        date__month=current_month
    ).aggregate(
        amount=Sum('amount_paid'),
        count=Count('id')
    )

    current_month_medical = MedicalBenefits.objects.filter(
        date__year=current_year,
        date__month=current_month
    ).aggregate(
        amount=Sum('amount_paid'),
        count=Count('id')
    )

    current_month_reimbursement = MedicalReimbursement.objects.filter(
        date__year=current_year,
        date__month=current_month
    ).aggregate(
        amount=Sum('amount_paid'),
        count=Count('id')
    )

    current_month_benefit_amount = (
            (current_month_cash['amount'] or 0) +
            (current_month_medical['amount'] or 0) +
            (current_month_reimbursement['amount'] or 0)
    )

    current_month_benefit_count = (
            (current_month_cash['count'] or 0) +
            (current_month_medical['count'] or 0) +
            (current_month_reimbursement['count'] or 0)
    )

    # ================================
    # NEW COMPREHENSIVE ANALYTICS
    # ================================

    # User Management Analytics
    total_users = User.objects.count()
    active_users = User.objects.filter(is_active=True).count()

    # Medical Infrastructure Analytics
    total_medical_units = MedicalUnit.objects.count()
    active_medical_units = MedicalUnit.objects.filter(is_active=True).count()

    # Financial Analytics
    contribution_stats_all = FactoryContribution.objects.annotate(
        fine_amount=F('total_amount_with_fine') - F('total_amount')
    ).aggregate(
        total_amount=Sum('total_amount'),
        total_fines=Sum('fine_amount')
    )
    total_contributions_amount = contribution_stats_all['total_amount'] or 0
    total_fines_amount = contribution_stats_all['total_fines'] or 0

    # Recent Activity Analytics (Last 30 days)
    thirty_days_ago = today - timedelta(days=30)
    recent_transfers = WorkerTransfer.objects.filter(transfer_date__gte=thirty_days_ago).count()
    recent_contracts = FactoryContractor.objects.filter(created_at__gte=thirty_days_ago).count()
    pending_inspections = FactoryInspection.objects.filter(status='pending').count()
    urgent_appeals = Appeal.objects.filter(appeal_status='urgent').count()

    # Management Analytics
    total_zones = Zone.objects.count()
    total_subzones = SubZone.objects.count()
    total_districts = District.objects.count()
    total_economic_activities = EconomicActivity.objects.count()
    total_designations = Designation.objects.count()

    # Factory Branch Analytics
    total_branches = FactoryBranch.objects.count()
    active_branches = FactoryBranch.objects.filter(is_active=True).count()

    # Inspector Analytics
    total_inspectors = Inspector.objects.count()
    active_inspectors = Inspector.objects.filter(is_active=True).count()

    # Benefit Type Analytics
    total_benefit_types = BenefitType.objects.count()
    active_benefit_types = BenefitType.objects.filter(is_active=True).count()

    # ================================
    # GROWTH CALCULATIONS
    # ================================

    # Previous month for comparison
    prev_month = today.replace(day=1) - timedelta(days=1)

    # Benefit growth calculation
    prev_month_cash = CashBenefits.objects.filter(
        date__year=prev_month.year,
        date__month=prev_month.month
    ).aggregate(amount=Sum('amount_paid'))['amount'] or 0

    prev_month_medical = MedicalBenefits.objects.filter(
        date__year=prev_month.year,
        date__month=prev_month.month
    ).aggregate(amount=Sum('amount_paid'))['amount'] or 0

    prev_month_reimbursement = MedicalReimbursement.objects.filter(
        date__year=prev_month.year,
        date__month=prev_month.month
    ).aggregate(amount=Sum('amount_paid'))['amount'] or 0

    prev_month_total = prev_month_cash + prev_month_medical + prev_month_reimbursement

    benefit_amount_growth = 0
    if prev_month_total > 0:
        benefit_amount_growth = ((current_month_benefit_amount - prev_month_total) / prev_month_total) * 100

    # ================================
    # MONTHLY TRENDS (Last 12 Months)
    # ================================

    monthly_labels = []
    monthly_benefit_data = []
    monthly_benefit_count_data = []

    for i in range(11, -1, -1):
        month_date = (today.replace(day=1) - timedelta(days=30 * i))
        monthly_labels.append(month_date.strftime('%b %Y'))

        # Calculate benefits for this month
        month_cash = CashBenefits.objects.filter(
            date__year=month_date.year,
            date__month=month_date.month
        ).aggregate(
            amount=Sum('amount_paid'),
            count=Count('id')
        )

        month_medical = MedicalBenefits.objects.filter(
            date__year=month_date.year,
            date__month=month_date.month
        ).aggregate(
            amount=Sum('amount_paid'),
            count=Count('id')
        )

        month_reimbursement = MedicalReimbursement.objects.filter(
            date__year=month_date.year,
            date__month=month_date.month
        ).aggregate(
            amount=Sum('amount_paid'),
            count=Count('id')
        )

        total_amount = (
                (month_cash['amount'] or 0) +
                (month_medical['amount'] or 0) +
                (month_reimbursement['amount'] or 0)
        )

        total_count = (
                (month_cash['count'] or 0) +
                (month_medical['count'] or 0) +
                (month_reimbursement['count'] or 0)
        )

        monthly_benefit_data.append(float(total_amount))
        monthly_benefit_count_data.append(total_count)

    # ================================
    # BENEFIT TYPE DISTRIBUTION
    # ================================

    benefit_type_labels = ['Cash Benefits', 'Medical Benefits', 'Medical Reimbursements']
    benefit_type_counts = [cash_benefits, medical_benefits, medical_reimbursements]
    benefit_type_amounts = [
        float(total_cash_amount),
        float(total_medical_amount),
        float(total_reimbursement_amount)
    ]

    # ================================
    # STATUS DISTRIBUTIONS
    # ================================

    # Benefit Status Distribution
    cash_status = CashBenefits.objects.values('status').annotate(count=Count('id'))
    medical_status = MedicalBenefits.objects.values('status').annotate(count=Count('id'))
    reimbursement_status = MedicalReimbursement.objects.values('status').annotate(count=Count('id'))

    # Combine status counts
    status_counts = defaultdict(int)
    for item in cash_status:
        status = item['status']
        if status:  # Only process non-None statuses
            status_counts[status] += item['count']
    for item in medical_status:
        status = item['status']
        if status:  # Only process non-None statuses
            status_counts[status] += item['count']
    for item in reimbursement_status:
        status = item['status']
        if status:  # Only process non-None statuses
            status_counts[status] += item['count']

    status_labels = []
    status_data = []
    for status, count in status_counts.items():
        if status:  # Ensure status is not None
            status_labels.append(status.title())
            status_data.append(count)

    # ================================
    # FACTORY ANALYTICS
    # ================================

    top_factories = Factory.objects.annotate(
        worker_count=Count('factory_workers')
    ).order_by('-worker_count')[:10]

    factory_labels = [factory.name for factory in top_factories]
    factory_worker_counts = [factory.worker_count for factory in top_factories]

    # ================================
    # COMPLIANCE ANALYTICS
    # ================================

    # Contribution Analytics
    contribution_stats = FactoryContribution.objects.aggregate(
        total_contributions=Count('id'),
        paid_contributions=Count('id', filter=Q(payment_status='paid')),
        total_amount=Sum('total_amount'),
        total_fines=Sum('total_amount_with_fine') - (total_amount),
        verified_contributions=Count('id', filter=Q(payment_verification='verified'))
    )

    contribution_completion_percentage = 0
    if contribution_stats['total_contributions'] > 0:
        contribution_completion_percentage = (
                                                     contribution_stats['paid_contributions'] / contribution_stats[
                                                 'total_contributions']
                                             ) * 100

    # Inspection Analytics
    inspection_stats = FactoryInspection.objects.aggregate(
        total_inspections=Count('id'),
        satisfied_inspections=Count('id', filter=Q(is_satisfied=True)),
        completed_inspections=Count('id', filter=Q(status='completed'))
    )

    inspection_satisfaction_percentage = 0
    if inspection_stats['total_inspections'] > 0:
        inspection_satisfaction_percentage = (
                                                     inspection_stats['satisfied_inspections'] / inspection_stats[
                                                 'total_inspections']
                                             ) * 100

    # Appeal Analytics
    appeal_stats = Appeal.objects.aggregate(
        total_appeals=Count('id'),
        resolved_appeals=Count('id', filter=Q(appeal_status='resolved')),
        under_review=Count('id', filter=Q(appeal_status='under_review')),
    )

    appeal_resolution_percentage = 0
    if appeal_stats['total_appeals'] > 0:
        appeal_resolution_percentage = (
                                               appeal_stats['resolved_appeals'] / appeal_stats['total_appeals']
                                       ) * 100

    # ================================
    # GEOGRAPHICAL DISTRIBUTION
    # ================================

    district_distribution = District.objects.annotate(
        factory_count=Count('factory'),
        worker_count=Count('factory__factory_workers')
    ).order_by('-factory_count')[:8]

    district_labels = [district.name for district in district_distribution]
    district_factory_counts = [district.factory_count for district in district_distribution]
    district_worker_counts = [district.worker_count for district in district_distribution]

    # ================================
    # CONTEXT PREPARATION
    # ================================

    context = {
        # Core Statistics
        'total_workers': total_workers,
        'total_dependents': total_dependents,
        'active_workers': active_workers,
        'total_factories': total_factories,
        'active_factories': active_factories,
        'total_contractors': total_contractors,
        'total_benefits': total_benefits,
        'total_benefit_amount': total_benefit_amount,
        'factory_contributions': FactoryContribution.objects.count(),

        # Current Month Stats
        'current_month_benefit_amount': current_month_benefit_amount,
        'current_month_benefit_count': current_month_benefit_count,

        # Growth Metrics
        'benefit_amount_growth': round(benefit_amount_growth, 2),

        # New Comprehensive Analytics
        'total_users': total_users,
        'active_users': active_users,
        'total_medical_units': total_medical_units,
        'active_medical_units': active_medical_units,
        'total_contributions_amount': total_contributions_amount,
        'total_fines_amount': total_fines_amount,
        'recent_transfers': recent_transfers,
        'recent_contracts': recent_contracts,
        'pending_inspections': pending_inspections,
        'urgent_appeals': urgent_appeals,
        'total_zones': total_zones,
        'total_subzones': total_subzones,
        'total_districts': total_districts,
        'total_economic_activities': total_economic_activities,
        'total_designations': total_designations,
        'total_branches': total_branches,
        'active_branches': active_branches,
        'total_inspectors': total_inspectors,
        'active_inspectors': active_inspectors,
        'total_benefit_types': total_benefit_types,
        'active_benefit_types': active_benefit_types,

        # Chart Data
        'monthly_labels': json.dumps(monthly_labels),
        'monthly_benefit_data': json.dumps(monthly_benefit_data),
        'monthly_benefit_count_data': json.dumps(monthly_benefit_count_data),

        'benefit_type_labels': json.dumps(benefit_type_labels),
        'benefit_type_counts': json.dumps(benefit_type_counts),
        'benefit_type_amounts': json.dumps(benefit_type_amounts),

        'status_labels': json.dumps(status_labels),
        'status_counts': json.dumps(status_data),

        'factory_labels': json.dumps(factory_labels),
        'factory_worker_counts': json.dumps(factory_worker_counts),

        'district_labels': json.dumps(district_labels),
        'district_factory_counts': json.dumps(district_factory_counts),
        'district_worker_counts': json.dumps(district_worker_counts),

        # Analytics
        'contribution_stats': contribution_stats,
        'contribution_completion_percentage': round(contribution_completion_percentage, 1),
        'inspection_stats': inspection_stats,
        'inspection_satisfaction_percentage': round(inspection_satisfaction_percentage, 1),
        'appeal_stats': appeal_stats,
        'appeal_resolution_percentage': round(appeal_resolution_percentage, 1),

        # Lists
        'top_factories': top_factories,
        'district_distribution': district_distribution,

        # Meta
        'current_month_name': today.strftime('%B %Y'),
        'last_updated': timezone.now(),
    }

    return render(request, 'analytics/co_registrar_dashboard.html', context)


@login_required
def co_contributor_essi_dashboard(request):
    today = now().date()
    current_year = today.year
    current_month = today.month

    # ================================
    # CORE STATISTICS
    # ================================

    # Worker Statistics
    total_workers = Worker.objects.count()
    total_dependents = Dependent.objects.count()
    active_workers = Worker.objects.filter(is_active=True).count()

    # Factory Statistics
    total_factories = Factory.objects.count()
    active_factories = Factory.objects.filter(is_active=True).count()
    total_contractors = Contractor.objects.count()

    # Benefit Statistics
    cash_benefits = CashBenefits.objects.count()
    medical_benefits = MedicalBenefits.objects.count()
    medical_reimbursements = MedicalReimbursement.objects.count()
    total_benefits = cash_benefits + medical_benefits + medical_reimbursements

    # Financial Statistics
    total_cash_amount = CashBenefits.objects.aggregate(total=Sum('amount_paid'))['total'] or 0
    total_medical_amount = MedicalBenefits.objects.aggregate(total=Sum('amount_paid'))['total'] or 0
    total_reimbursement_amount = MedicalReimbursement.objects.aggregate(total=Sum('amount_paid'))['total'] or 0
    total_benefit_amount = total_cash_amount + total_medical_amount + total_reimbursement_amount

    # Current Month Benefits
    current_month_cash = CashBenefits.objects.filter(
        date__year=current_year,
        date__month=current_month
    ).aggregate(
        amount=Sum('amount_paid'),
        count=Count('id')
    )

    current_month_medical = MedicalBenefits.objects.filter(
        date__year=current_year,
        date__month=current_month
    ).aggregate(
        amount=Sum('amount_paid'),
        count=Count('id')
    )

    current_month_reimbursement = MedicalReimbursement.objects.filter(
        date__year=current_year,
        date__month=current_month
    ).aggregate(
        amount=Sum('amount_paid'),
        count=Count('id')
    )

    current_month_benefit_amount = (
            (current_month_cash['amount'] or 0) +
            (current_month_medical['amount'] or 0) +
            (current_month_reimbursement['amount'] or 0)
    )

    current_month_benefit_count = (
            (current_month_cash['count'] or 0) +
            (current_month_medical['count'] or 0) +
            (current_month_reimbursement['count'] or 0)
    )

    # ================================
    # NEW COMPREHENSIVE ANALYTICS
    # ================================

    # User Management Analytics
    total_users = User.objects.count()
    active_users = User.objects.filter(is_active=True).count()

    # Medical Infrastructure Analytics
    total_medical_units = MedicalUnit.objects.count()
    active_medical_units = MedicalUnit.objects.filter(is_active=True).count()

    # Financial Analytics
    contribution_stats_all = FactoryContribution.objects.annotate(
        fine_amount=F('total_amount_with_fine') - F('total_amount')
    ).aggregate(
        total_amount=Sum('total_amount'),
        total_fines=Sum('fine_amount')
    )
    total_contributions_amount = contribution_stats_all['total_amount'] or 0
    total_fines_amount = contribution_stats_all['total_fines'] or 0

    # Recent Activity Analytics (Last 30 days)
    thirty_days_ago = today - timedelta(days=30)
    recent_transfers = WorkerTransfer.objects.filter(transfer_date__gte=thirty_days_ago).count()
    recent_contracts = FactoryContractor.objects.filter(created_at__gte=thirty_days_ago).count()
    pending_inspections = FactoryInspection.objects.filter(status='pending').count()
    urgent_appeals = Appeal.objects.filter(appeal_status='urgent').count()

    # Management Analytics
    total_zones = Zone.objects.count()
    total_subzones = SubZone.objects.count()
    total_districts = District.objects.count()
    total_economic_activities = EconomicActivity.objects.count()
    total_designations = Designation.objects.count()

    # Factory Branch Analytics
    total_branches = FactoryBranch.objects.count()
    active_branches = FactoryBranch.objects.filter(is_active=True).count()

    # Inspector Analytics
    total_inspectors = Inspector.objects.count()
    active_inspectors = Inspector.objects.filter(is_active=True).count()

    # Benefit Type Analytics
    total_benefit_types = BenefitType.objects.count()
    active_benefit_types = BenefitType.objects.filter(is_active=True).count()

    # ================================
    # GROWTH CALCULATIONS
    # ================================

    # Previous month for comparison
    prev_month = today.replace(day=1) - timedelta(days=1)

    # Benefit growth calculation
    prev_month_cash = CashBenefits.objects.filter(
        date__year=prev_month.year,
        date__month=prev_month.month
    ).aggregate(amount=Sum('amount_paid'))['amount'] or 0

    prev_month_medical = MedicalBenefits.objects.filter(
        date__year=prev_month.year,
        date__month=prev_month.month
    ).aggregate(amount=Sum('amount_paid'))['amount'] or 0

    prev_month_reimbursement = MedicalReimbursement.objects.filter(
        date__year=prev_month.year,
        date__month=prev_month.month
    ).aggregate(amount=Sum('amount_paid'))['amount'] or 0

    prev_month_total = prev_month_cash + prev_month_medical + prev_month_reimbursement

    benefit_amount_growth = 0
    if prev_month_total > 0:
        benefit_amount_growth = ((current_month_benefit_amount - prev_month_total) / prev_month_total) * 100

    # ================================
    # MONTHLY TRENDS (Last 12 Months)
    # ================================

    monthly_labels = []
    monthly_benefit_data = []
    monthly_benefit_count_data = []

    for i in range(11, -1, -1):
        month_date = (today.replace(day=1) - timedelta(days=30 * i))
        monthly_labels.append(month_date.strftime('%b %Y'))

        # Calculate benefits for this month
        month_cash = CashBenefits.objects.filter(
            date__year=month_date.year,
            date__month=month_date.month
        ).aggregate(
            amount=Sum('amount_paid'),
            count=Count('id')
        )

        month_medical = MedicalBenefits.objects.filter(
            date__year=month_date.year,
            date__month=month_date.month
        ).aggregate(
            amount=Sum('amount_paid'),
            count=Count('id')
        )

        month_reimbursement = MedicalReimbursement.objects.filter(
            date__year=month_date.year,
            date__month=month_date.month
        ).aggregate(
            amount=Sum('amount_paid'),
            count=Count('id')
        )

        total_amount = (
                (month_cash['amount'] or 0) +
                (month_medical['amount'] or 0) +
                (month_reimbursement['amount'] or 0)
        )

        total_count = (
                (month_cash['count'] or 0) +
                (month_medical['count'] or 0) +
                (month_reimbursement['count'] or 0)
        )

        monthly_benefit_data.append(float(total_amount))
        monthly_benefit_count_data.append(total_count)

    # ================================
    # BENEFIT TYPE DISTRIBUTION
    # ================================

    benefit_type_labels = ['Cash Benefits', 'Medical Benefits', 'Medical Reimbursements']
    benefit_type_counts = [cash_benefits, medical_benefits, medical_reimbursements]
    benefit_type_amounts = [
        float(total_cash_amount),
        float(total_medical_amount),
        float(total_reimbursement_amount)
    ]

    # ================================
    # STATUS DISTRIBUTIONS
    # ================================

    # Benefit Status Distribution
    cash_status = CashBenefits.objects.values('status').annotate(count=Count('id'))
    medical_status = MedicalBenefits.objects.values('status').annotate(count=Count('id'))
    reimbursement_status = MedicalReimbursement.objects.values('status').annotate(count=Count('id'))

    # Combine status counts
    status_counts = defaultdict(int)
    for item in cash_status:
        status = item['status']
        if status:  # Only process non-None statuses
            status_counts[status] += item['count']
    for item in medical_status:
        status = item['status']
        if status:  # Only process non-None statuses
            status_counts[status] += item['count']
    for item in reimbursement_status:
        status = item['status']
        if status:  # Only process non-None statuses
            status_counts[status] += item['count']

    status_labels = []
    status_data = []
    for status, count in status_counts.items():
        if status:  # Ensure status is not None
            status_labels.append(status.title())
            status_data.append(count)

    # ================================
    # FACTORY ANALYTICS
    # ================================

    top_factories = Factory.objects.annotate(
        worker_count=Count('factory_workers')
    ).order_by('-worker_count')[:10]

    factory_labels = [factory.name for factory in top_factories]
    factory_worker_counts = [factory.worker_count for factory in top_factories]

    # ================================
    # COMPLIANCE ANALYTICS
    # ================================

    # Contribution Analytics
    contribution_stats = FactoryContribution.objects.aggregate(
        total_contributions=Count('id'),
        paid_contributions=Count('id', filter=Q(payment_status='paid')),
        total_amount=Sum('total_amount'),
        total_fines=Sum('total_amount_with_fine') - (total_amount),
        verified_contributions=Count('id', filter=Q(payment_verification='verified'))
    )

    contribution_completion_percentage = 0
    if contribution_stats['total_contributions'] > 0:
        contribution_completion_percentage = (
                                                     contribution_stats['paid_contributions'] / contribution_stats[
                                                 'total_contributions']
                                             ) * 100

    # Inspection Analytics
    inspection_stats = FactoryInspection.objects.aggregate(
        total_inspections=Count('id'),
        satisfied_inspections=Count('id', filter=Q(is_satisfied=True)),
        completed_inspections=Count('id', filter=Q(status='completed'))
    )

    inspection_satisfaction_percentage = 0
    if inspection_stats['total_inspections'] > 0:
        inspection_satisfaction_percentage = (
                                                     inspection_stats['satisfied_inspections'] / inspection_stats[
                                                 'total_inspections']
                                             ) * 100

    # Appeal Analytics
    appeal_stats = Appeal.objects.aggregate(
        total_appeals=Count('id'),
        resolved_appeals=Count('id', filter=Q(appeal_status='resolved')),
        under_review=Count('id', filter=Q(appeal_status='under_review')),
    )

    appeal_resolution_percentage = 0
    if appeal_stats['total_appeals'] > 0:
        appeal_resolution_percentage = (
                                               appeal_stats['resolved_appeals'] / appeal_stats['total_appeals']
                                       ) * 100

    # ================================
    # GEOGRAPHICAL DISTRIBUTION
    # ================================

    district_distribution = District.objects.annotate(
        factory_count=Count('factory'),
        worker_count=Count('factory__factory_workers')
    ).order_by('-factory_count')[:8]

    district_labels = [district.name for district in district_distribution]
    district_factory_counts = [district.factory_count for district in district_distribution]
    district_worker_counts = [district.worker_count for district in district_distribution]

    # ================================
    # CONTEXT PREPARATION
    # ================================

    context = {
        # Core Statistics
        'total_workers': total_workers,
        'total_dependents': total_dependents,
        'active_workers': active_workers,
        'total_factories': total_factories,
        'active_factories': active_factories,
        'total_contractors': total_contractors,
        'total_benefits': total_benefits,
        'total_benefit_amount': total_benefit_amount,
        'factory_contributions': FactoryContribution.objects.count(),

        # Current Month Stats
        'current_month_benefit_amount': current_month_benefit_amount,
        'current_month_benefit_count': current_month_benefit_count,

        # Growth Metrics
        'benefit_amount_growth': round(benefit_amount_growth, 2),

        # New Comprehensive Analytics
        'total_users': total_users,
        'active_users': active_users,
        'total_medical_units': total_medical_units,
        'active_medical_units': active_medical_units,
        'total_contributions_amount': total_contributions_amount,
        'total_fines_amount': total_fines_amount,
        'recent_transfers': recent_transfers,
        'recent_contracts': recent_contracts,
        'pending_inspections': pending_inspections,
        'urgent_appeals': urgent_appeals,
        'total_zones': total_zones,
        'total_subzones': total_subzones,
        'total_districts': total_districts,
        'total_economic_activities': total_economic_activities,
        'total_designations': total_designations,
        'total_branches': total_branches,
        'active_branches': active_branches,
        'total_inspectors': total_inspectors,
        'active_inspectors': active_inspectors,
        'total_benefit_types': total_benefit_types,
        'active_benefit_types': active_benefit_types,

        # Chart Data
        'monthly_labels': json.dumps(monthly_labels),
        'monthly_benefit_data': json.dumps(monthly_benefit_data),
        'monthly_benefit_count_data': json.dumps(monthly_benefit_count_data),

        'benefit_type_labels': json.dumps(benefit_type_labels),
        'benefit_type_counts': json.dumps(benefit_type_counts),
        'benefit_type_amounts': json.dumps(benefit_type_amounts),

        'status_labels': json.dumps(status_labels),
        'status_counts': json.dumps(status_data),

        'factory_labels': json.dumps(factory_labels),
        'factory_worker_counts': json.dumps(factory_worker_counts),

        'district_labels': json.dumps(district_labels),
        'district_factory_counts': json.dumps(district_factory_counts),
        'district_worker_counts': json.dumps(district_worker_counts),

        # Analytics
        'contribution_stats': contribution_stats,
        'contribution_completion_percentage': round(contribution_completion_percentage, 1),
        'inspection_stats': inspection_stats,
        'inspection_satisfaction_percentage': round(inspection_satisfaction_percentage, 1),
        'appeal_stats': appeal_stats,
        'appeal_resolution_percentage': round(appeal_resolution_percentage, 1),

        # Lists
        'top_factories': top_factories,
        'district_distribution': district_distribution,

        # Meta
        'current_month_name': today.strftime('%B %Y'),
        'last_updated': timezone.now(),
    }

    return render(request, 'analytics/co_contributor_dashboard.html', context)
