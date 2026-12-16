from django.db import models

from accounts.models import SoftDeleteMixin


class EmployeeProfile(SoftDeleteMixin):
    """
    Extended HR profile for a User.

    The accounts.User already holds authentication-level fields
    (employee_code, phone_number, profile_picture, employee_type, role,
    reporting_manager).  This model stores everything the HR/payroll
    side needs: department, designation, base pay, bank details,
    statutory numbers, and contact information.
    """

    GENDER_CHOICES = (
        ("M", "Male"),
        ("F", "Female"),
        ("O", "Other / Prefer not to say"),
    )

    # ── Core Identity ────────────────────────────────────────────────────────

    user = models.OneToOneField(
        "accounts.User",
        on_delete=models.CASCADE,
        related_name="employee_profile",
        db_column="user_id",
    )

    department = models.ForeignKey(
        "departments.Department",
        on_delete=models.PROTECT,
        related_name="employees",
        db_column="department_id",
    )

    designation = models.ForeignKey(
        "designations.Designation",
        on_delete=models.PROTECT,
        related_name="employees",
        db_column="designation_id",
    )

    # ── Service Dates ────────────────────────────────────────────────────────

    date_of_joining = models.DateField(
        db_column="date_of_joining",
    )

    date_of_birth = models.DateField(
        null=True,
        blank=True,
        db_column="date_of_birth",
    )

    date_of_leaving = models.DateField(
        null=True,
        blank=True,
        db_column="date_of_leaving",
        help_text="Populated on separation / resignation",
    )

    gender = models.CharField(
        max_length=1,
        choices=GENDER_CHOICES,
        null=True,
        blank=True,
        db_column="gender",
    )

    caste_category = models.CharField(
        max_length=255,
        null=True,
        blank=True,
        db_column="caste_category",
    )    

    # ── Monthly Honorarium ───────────────────────────────────────────────────

    monthly_honorarium = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        db_column="monthly_honorarium",
        help_text="Gross base pay (Monthly Honorarium) in INR — the figure before any deductions",
    )

    # ── Job Seeker Details ───────────────────────────────────────────────────
    job_seeker_id = models.CharField(max_length=100, null=True, blank=True, db_column="job_seeker_id")
    theme = models.TextField(null=True, blank=True, db_column="theme")

    # ── Bank Details ─────────────────────────────────────────────────────────

    bank_name = models.CharField(
        max_length=200,
        null=True,
        blank=True,
        db_column="bank_name",
    )

    bank_account_number = models.CharField(
        max_length=50,
        null=True,
        blank=True,
        db_column="bank_account_number",
    )

    bank_ifsc = models.CharField(
        max_length=20,
        null=True,
        blank=True,
        db_column="bank_ifsc",
    )

    bank_branch = models.CharField(
        max_length=200,
        null=True,
        blank=True,
        db_column="bank_branch",
    )

    # ── Statutory / Compliance Numbers ───────────────────────────────────────

    pan_number = models.CharField(
        max_length=20,
        null=True,
        blank=True,
        db_column="pan_number",
        help_text="Permanent Account Number — mandatory for TDS deductions",
    )

    uan_number = models.CharField(
        max_length=20,
        null=True,
        blank=True,
        db_column="uan_number",
        help_text="Universal Account Number — mandatory for EPF deductions",
    )

    esic_ip_number = models.CharField(
        max_length=20,
        null=True,
        blank=True,
        db_column="esic_ip_number",
        help_text="ESIC Insurance Policy (IP) Number",
    )

    aadhaar_number = models.CharField(
        max_length=20,
        null=True,
        blank=True,
        db_column="aadhaar_number",
    )

    # ── Address ──────────────────────────────────────────────────────────────

    address = models.TextField(
        null=True,
        blank=True,
        db_column="address",
    )

    city = models.CharField(
        max_length=100,
        null=True,
        blank=True,
        db_column="city",
    )

    state = models.CharField(
        max_length=100,
        null=True,
        blank=True,
        db_column="state",
    )

    pincode = models.CharField(
        max_length=10,
        null=True,
        blank=True,
        db_column="pincode",
    )

    # ── Emergency Contact ────────────────────────────────────────────────────

    emergency_contact_name = models.CharField(
        max_length=200,
        null=True,
        blank=True,
        db_column="emergency_contact_name",
    )

    emergency_contact_phone = models.CharField(
        max_length=15,
        null=True,
        blank=True,
        db_column="emergency_contact_phone",
    )

    emergency_contact_relation = models.CharField(
        max_length=100,
        null=True,
        blank=True,
        db_column="emergency_contact_relation",
    )

    class Meta:
        db_table = "emp_profiles"
        ordering = ["user__employee_code"]

    def __str__(self):
        return (
            f"{self.user.employee_code} – "
            f"{self.user.get_full_name()} "
            f"[{self.designation.name}]"
        )

class TDSForm(SoftDeleteMixin):
    """
    Stores quarterly TDS Forms (PDFs) uploaded by the Admin.
    Employees can only view and download their own records.
    """
    QUARTER_CHOICES = (
        ("Q1", "Quarter 1"),
        ("Q2", "Quarter 2"),
        ("Q3", "Quarter 3"),
        ("Q4", "Quarter 4"),
    )

    employee = models.ForeignKey(
        "accounts.User",
        on_delete=models.CASCADE,
        related_name="tds_forms",
        db_column="user_id"
    )
    financial_year = models.CharField(
        max_length=9, 
        help_text="e.g., 2025-2026",
        db_column="financial_year"
    )
    quarter = models.CharField(
        max_length=2, 
        choices=QUARTER_CHOICES,
        db_column="quarter"
    )
    form_pdf = models.FileField(
        upload_to="tds_forms/%Y/",
        db_column="form_pdf"
    )

    class Meta:
        db_table = "tds_forms"
        ordering = ["-created_at"]
        # Prevents admin from accidentally uploading duplicate forms for the same quarter
        unique_together = ["employee", "financial_year", "quarter"]

    def __str__(self):
        return f"{self.employee.employee_code} - TDS {self.financial_year} {self.quarter}"

class EPFForm(SoftDeleteMixin):
    """
    Stores quarterly EPF Forms (PDFs) uploaded by the Admin.
    Employees can only view and download their own records.
    """
    MONTH_CHOICES = (
        ("M1", "January"),
        ("M2", "February"),
        ("M3", "March"),
        ("M4", "April"),
        ("M5", "May"),
        ("M6", "June"),
        ("M7", "July"),
        ("M8", "August"),
        ("M9", "September"),
        ("M10", "October"),
        ("M11", "November"),
        ("M12", "December"),
    )

    employee = models.ForeignKey(
        "accounts.User",
        on_delete=models.CASCADE,
        related_name="epf_forms",
        db_column="user_id"
    )
    financial_year = models.CharField(
        max_length=9, 
        help_text="e.g., 2025-2026",
        db_column="financial_year"
    )
    month = models.CharField(
        max_length=50, 
        choices=MONTH_CHOICES,
        db_column="month"
    )
    form_pdf = models.FileField(
        upload_to="epf_forms/%Y/",
        db_column="form_pdf"
    )

    class Meta:
        db_table = "epf_forms"
        ordering = ["-created_at"]
        # Prevents admin from accidentally uploading duplicate forms for the same month
        unique_together = ["employee", "financial_year", "month"]

    def __str__(self):
        return f"{self.employee.employee_code} - EPF {self.financial_year} {self.month}"

class ESICForm(SoftDeleteMixin):
    """
    Stores quarterly ESIC Forms (PDFs) uploaded by the Admin.
    Employees can only view and download their own records.
    """
    MONTH_CHOICES = (
        ("M1", "January"),
        ("M2", "February"),
        ("M3", "March"),
        ("M4", "April"),
        ("M5", "May"),
        ("M6", "June"),
        ("M7", "July"),
        ("M8", "August"),
        ("M9", "September"),
        ("M10", "October"),
        ("M11", "November"),
        ("M12", "December"),
    )

    employee = models.ForeignKey(
        "accounts.User",
        on_delete=models.CASCADE,
        related_name="esic_forms",
        db_column="user_id"
    )
    financial_year = models.CharField(
        max_length=9, 
        help_text="e.g., 2025-2026",
        db_column="financial_year"
    )
    month = models.CharField(
        max_length=50, 
        choices=MONTH_CHOICES,
        db_column="month"
    )
    form_pdf = models.FileField(
        upload_to="esic_forms/%Y/",
        db_column="form_pdf"
    )

    class Meta:
        db_table = "esic_forms"
        ordering = ["-created_at"]
        # Prevents admin from accidentally uploading duplicate forms for the same month
        unique_together = ["employee", "financial_year", "month"]

    def __str__(self):
        return f"{self.employee.employee_code} - ESIC {self.financial_year} {self.month}"            