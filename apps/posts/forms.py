from django import forms

from .models import Comment, Post


class MultipleImageInput(forms.ClearableFileInput):
    allow_multiple_selected = True


class MultipleImageField(forms.ImageField):
    widget = MultipleImageInput

    def clean(self, data, initial=None):
        if not data:
            return []
        files = data if isinstance(data, (list, tuple)) else [data]
        cleaned = [super(MultipleImageField, self).clean(item, None) for item in files]
        for image in cleaned:
            if image.size > 5 * 1024 * 1024:
                raise forms.ValidationError("Each image must be 5 MB or smaller.")
        return cleaned


class PostForm(forms.ModelForm):
    images = MultipleImageField(
        required=False,
        label="Photos",
        help_text="Choose up to 5 images total. Each image may be up to 5 MB.",
        widget=MultipleImageInput(attrs={"accept": "image/*"}),
    )

    class Meta:
        model = Post
        fields = ["caption"]
        widgets = {"caption": forms.Textarea(attrs={"rows": 4, "placeholder": "Write a caption…"})}

    def clean_images(self):
        images = self.cleaned_data["images"]
        if len(images) > 5:
            raise forms.ValidationError("Choose no more than 5 images for one post.")
        return images


class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ["body"]
        widgets = {
            "body": forms.TextInput(
                attrs={"placeholder": "Add a thoughtful comment…", "aria-label": "Comment"}
            )
        }
