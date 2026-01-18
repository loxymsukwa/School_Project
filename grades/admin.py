from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.models import User

# Import your models
from .models import Student, Subject, Grade

# Check if UserProfile exists in models (it should after migration)
UserProfile = None
try:
    from .models import UserProfile
except ImportError:
    # UserProfile might not exist in initial state
    pass


# Only customize User admin if UserProfile exists
if UserProfile:
    class UserProfileInline(admin.StackedInline):
        model = UserProfile
        can_delete = False
        verbose_name_plural = 'User Profile'
        max_num = 1
        min_num = 1
    
    # Create a custom UserAdmin
    class CustomUserAdmin(UserAdmin):
        inlines = [UserProfileInline]
        
        def get_role(self, obj):
            try:
                return obj.profile.get_role_display()
            except:
                return "No Role"
        get_role.short_description = 'Role'
        
        list_display = UserAdmin.list_display + ('get_role',)
        list_filter = UserAdmin.list_filter + ('profile__role',)
    
    # Register/Unregister logic
    if admin.site.is_registered(User):
        admin.site.unregister(User)
    admin.site.register(User, CustomUserAdmin)
    
    # Register UserProfile admin separately
    @admin.register(UserProfile)
    class UserProfileAdmin(admin.ModelAdmin):
        list_display = ('user', 'role', 'forms_responsible')
        list_filter = ('role',)
        search_fields = ('user__username', 'user__email', 'forms_responsible')


# Your existing admin classes - KEEP THESE AS THEY WERE
@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ('student_id', 'first_name', 'last_name', 'form', 'class_level', 'linked_user', 'assigned_password_status')
    list_filter = ('form',)
    search_fields = ('first_name', 'last_name', 'student_id')

    def get_exclude(self, request, obj=None):
        if not request.user.is_superuser:
            return ('user',)
        return None

    def get_fields(self, request, obj=None):
        fields = ['student_id', 'first_name', 'last_name', 'form']
        if request.user.is_superuser:
            fields.append('user')
        fields.append('assigned_password')
        return fields
    
    def class_level(self, obj):
        return obj.level
    class_level.short_description = 'Level'

    def linked_user(self, obj):
        return obj.user.username if obj.user else ''
    linked_user.short_description = 'User'
    
    def assigned_password_status(self, obj):
        return "✓ Set" if obj.assigned_password else "✗ Not set"
    assigned_password_status.short_description = 'Password'


@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    list_display = ('name',)
    search_fields = ('name',)


@admin.register(Grade)
class GradeAdmin(admin.ModelAdmin):
    list_display = ('student', 'subject', 'score', 'letter', 'term', 'created_at', 'student_form')
    list_filter = ('term', 'subject', 'student__form')
    search_fields = ('student__first_name', 'student__last_name', 'student__student_id')
    autocomplete_fields = ['student', 'subject']

    def get_queryset(self, request):
        """Restrict teachers to only see grades for students in their authorized forms."""
        qs = super().get_queryset(request)
        if not request.user.is_superuser:
            try:
                user_profile = request.user.profile
                if user_profile.is_teacher:
                    authorized_forms = user_profile.get_responsible_forms()
                    if authorized_forms:
                        qs = qs.filter(student__form__in=authorized_forms)
            except:
                # If profile doesn't exist or error, show no grades
                qs = qs.none()
        return qs

    def get_form(self, request, obj=None, **kwargs):
        """Customize the form to add student filtering based on selected form."""
        form = super().get_form(request, obj, **kwargs)

        # Get the current form selection from GET parameters or object
        current_form = request.GET.get('student__form__exact')
        if not current_form and obj:
            current_form = obj.student.form

        # Filter students based on form if one is selected
        if current_form:
            form.base_fields['student'].queryset = Student.objects.filter(form=current_form)
        else:
            # If no form selected, show all students (or restrict based on teacher permissions)
            if not request.user.is_superuser:
                try:
                    user_profile = request.user.profile
                    if user_profile.is_teacher:
                        authorized_forms = user_profile.get_responsible_forms()
                        if authorized_forms:
                            form.base_fields['student'].queryset = Student.objects.filter(form__in=authorized_forms)
                        else:
                            form.base_fields['student'].queryset = Student.objects.none()
                except:
                    form.base_fields['student'].queryset = Student.objects.none()
            else:
                form.base_fields['student'].queryset = Student.objects.all()

        return form

    def student_form(self, obj):
        """Display the student's form/class."""
        return obj.student.get_form_display()
    student_form.short_description = 'Form'

    def changelist_view(self, request, extra_context=None):
        """Add form selection and student data to the changelist view."""
        extra_context = extra_context or {}

        # Add form choices
        extra_context['form_choices'] = Student.FORM_CHOICES

        # Add current form filter to context
        current_form = request.GET.get('student__form__exact')
        if current_form:
            extra_context['current_form'] = current_form
            extra_context['current_form_display'] = dict(Student.FORM_CHOICES).get(current_form, current_form)

            # Get student count for current form
            if request.user.is_superuser:
                student_count = Student.objects.filter(form=current_form).count()
            else:
                try:
                    user_profile = request.user.profile
                    if user_profile.is_teacher and current_form in user_profile.get_responsible_forms():
                        student_count = Student.objects.filter(form=current_form).count()
                    else:
                        student_count = 0
                except:
                    student_count = 0
            extra_context['student_count'] = student_count

        return super().changelist_view(request, extra_context)