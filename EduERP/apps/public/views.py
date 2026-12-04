from django.contrib import messages
from django.contrib.auth import authenticate, get_user_model, login
from django.contrib.auth.forms import AuthenticationForm
from django.http import JsonResponse
from django.shortcuts import redirect, render
from django.urls import reverse

User = get_user_model()
# Create your views here.


def home(request):
    return render(request, "public/home.html")


def about(request):
    return render(request, "public/about.html")


def contact(request):
    return render(request, "public/contact.html")


def _login_redirect_url(user):
    return (
        reverse("portal_home")
        if hasattr(user, "faculty_profile")
        else reverse("dashboard:admin_dashboard")
    )


def _is_ajax(request):
    return request.headers.get("x-requested-with") == "XMLHttpRequest"


def login_page(request):
    form = AuthenticationForm(request, data=request.POST or None)
    if request.method == "POST":
        username_or_email = request.POST.get("username")
        password = request.POST.get("password")

        if form.is_valid():
            user = form.get_user()
            if hasattr(user, "faculty_profile") and not user.faculty_profile.status:
                form.add_error(
                    None,
                    "Your faculty profile is inactive. Please contact your institute.",
                )
                if _is_ajax(request):
                    return JsonResponse(
                        {"error": "Your faculty profile is inactive."},
                        status=403,
                    )
                return render(request, "public/login_page.html", {"form": form})
            login(request, user)
            redirect_url = _login_redirect_url(user)
            if _is_ajax(request):
                return JsonResponse({"redirect_url": redirect_url})
            return redirect(redirect_url)

        if username_or_email and password:
            matching_email_users = User.objects.filter(email__iexact=username_or_email)
            faculty_accounts = matching_email_users.filter(
                faculty_profile__isnull=False
            ).distinct()
            if faculty_accounts.count() == 1:
                user_obj = faculty_accounts.first()
            elif faculty_accounts.count() > 1 or matching_email_users.count() > 1:
                form.add_error(
                    None,
                    "This email is linked to more than one account. Please contact your institute owner.",
                )
                if _is_ajax(request):
                    return JsonResponse(
                        {"error": "This email is linked to more than one account."},
                        status=400,
                    )
                return render(request, "public/login_page.html", {"form": form})
            else:
                user_obj = matching_email_users.first()

            if user_obj:
                user = authenticate(
                    request, username=user_obj.username, password=password
                )
                if user is not None:
                    if (
                        hasattr(user, "faculty_profile")
                        and not user.faculty_profile.status
                    ):
                        form.add_error(
                            None,
                            "Your faculty profile is inactive. Please contact your institute.",
                        )
                        if _is_ajax(request):
                            return JsonResponse(
                                {"error": "Your faculty profile is inactive."},
                                status=403,
                            )
                        return render(request, "public/login_page.html", {"form": form})
                    login(request, user)
                    redirect_url = _login_redirect_url(user)
                    if _is_ajax(request):
                        return JsonResponse({"redirect_url": redirect_url})
                    return redirect(redirect_url)

        form.add_error(None, "")

    return render(request, "public/login_page.html", {"form": form})


def register(request):
    messages.info(
        request,
        "EduERP accounts are created through an institute invite. Ask your institute owner to invite you.",
    )
    return redirect("public:login_page")
