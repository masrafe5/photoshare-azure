from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from .models import User, Photo, Comment


class LoginForm(AuthenticationForm):
    username = forms.CharField(widget=forms.TextInput(attrs={
        'class': 'form-input', 'placeholder': 'Username'
    }))
    password = forms.CharField(widget=forms.PasswordInput(attrs={
        'class': 'form-input', 'placeholder': 'Password'
    }))


class ConsumerRegisterForm(UserCreationForm):
    email = forms.EmailField(widget=forms.EmailInput(attrs={
        'class': 'form-input', 'placeholder': 'Email address'
    }))

    class Meta:
        model = User
        fields = ('username', 'email', 'password1', 'password2')
        widgets = {
            'username': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Username'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['password1'].widget.attrs.update({'class': 'form-input', 'placeholder': 'Password'})
        self.fields['password2'].widget.attrs.update({'class': 'form-input', 'placeholder': 'Confirm password'})

    def save(self, commit=True):
        user = super().save(commit=False)
        user.role = User.ROLE_CONSUMER
        if commit:
            user.save()
        return user


class PhotoUploadForm(forms.ModelForm):
    class Meta:
        model = Photo
        fields = ('title', 'caption', 'image', 'location', 'people_present', 'tags', 'is_public')
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'Photo title'}),
            'caption': forms.Textarea(attrs={'class': 'form-input', 'rows': 3, 'placeholder': 'Write a caption...'}),
            'image': forms.FileInput(attrs={'class': 'file-input', 'accept': 'image/*'}),
            'location': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'e.g. London, UK'}),
            'people_present': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'e.g. Alice, Bob, Charlie'}),
            'tags': forms.TextInput(attrs={'class': 'form-input', 'placeholder': 'e.g. nature, travel, portrait'}),
            'is_public': forms.CheckboxInput(attrs={'class': 'form-checkbox'}),
        }


class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ('text',)
        widgets = {
            'text': forms.Textarea(attrs={
                'class': 'form-input',
                'rows': 2,
                'placeholder': 'Add a comment...'
            })
        }


class SearchForm(forms.Form):
    q = forms.CharField(required=False, widget=forms.TextInput(attrs={
        'class': 'search-input',
        'placeholder': 'Search photos, locations, people...',
        'autocomplete': 'off'
    }))
    location = forms.CharField(required=False, widget=forms.TextInput(attrs={
        'class': 'form-input', 'placeholder': 'Filter by location'
    }))
    sort = forms.ChoiceField(
        required=False,
        choices=[('newest', 'Newest'), ('oldest', 'Oldest'), ('top_rated', 'Top Rated'), ('most_viewed', 'Most Viewed')],
        widget=forms.Select(attrs={'class': 'form-select'})
    )
