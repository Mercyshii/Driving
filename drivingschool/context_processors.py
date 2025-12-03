def school_context(request):
    context = {}
    if request.user.is_authenticated and hasattr(request.user, 'school') and request.user.school:
        context['user_school'] = request.user.school
    return context
