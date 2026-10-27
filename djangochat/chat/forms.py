from django import forms
from django.contrib.auth import authenticate, get_user_model
from django.contrib.auth.forms import UserCreationForm
from django.core.exceptions import ValidationError


User = get_user_model()


class RegistrationForm(UserCreationForm):
    email = forms.EmailField(max_length=150)

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("email",)

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        if User.objects.filter(username__iexact=email).exists():
            raise ValidationError("An account with this email already exists.")
        return email

    def save(self, commit=True):
        user = super().save(commit=False)
        user.username = self.cleaned_data["email"]
        user.email = self.cleaned_data["email"]
        if commit:
            user.save()
        return user


class EmailLoginForm(forms.Form):
    email = forms.EmailField()
    password = forms.CharField(widget=forms.PasswordInput)

    def clean(self):
        cleaned_data = super().clean()
        email = cleaned_data.get("email", "").strip().lower()
        password = cleaned_data.get("password")
        if email and password:
            self.user = authenticate(self.request, username=email, password=password)
            if self.user is None:
                raise ValidationError("Email or password is incorrect.")
        return cleaned_data

    def __init__(self, *args, request=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.request = request


class JoinRoomForm(forms.Form):
    room_name = forms.CharField(max_length=100)


class MessageForm(forms.Form):
    room_id = forms.IntegerField(min_value=1)
    message = forms.CharField(max_length=2000, strip=True)


class DirectMessageForm(forms.Form):
    conversation_id = forms.IntegerField(min_value=1)
    message = forms.CharField(max_length=2000, strip=True)


class StartConversationForm(forms.Form):
    email = forms.EmailField()

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        if not User.objects.filter(username__iexact=email).exists():
            raise ValidationError("No account was found with that email.")
        return email
