from django import forms


class JoinRoomForm(forms.Form):
    room_name = forms.CharField(max_length=100)
    username = forms.CharField(max_length=80)


class MessageForm(forms.Form):
    room_id = forms.IntegerField(min_value=1)
    username = forms.CharField(max_length=80)
    message = forms.CharField(max_length=2000, strip=True)
