# encoding: utf-8

from django.test import TestCase

from taggit.models import Tag
from test_app.models import Content, MyContent, MyCustomTag

from taggit_labels.widgets import LabelWidget


class LabelTest(TestCase):

    def setUp(self):
        Tag.objects.create(name="Python", slug="python")
        Tag.objects.create(name="Django", slug="django")
        Tag.objects.create(name="Advanced Computering", slug="advanced-computering")
        MyCustomTag.objects.create(name="Coffee", slug="coffee")
        MyCustomTag.objects.create(name="tea", slug="tea")
        MyCustomTag.objects.create(name=u"À bientôt", slug="a-bientot")
        self.article = Content.objects.create(title="My test")
        self.article.tags.add("Python")
        self.post = MyContent.objects.create(title="My test")
        self.post.tags.add("Coffee")

    def test_initialization(self):
        customized_widget = LabelWidget(model=MyCustomTag)
        self.assertEqual(customized_widget.model, MyCustomTag)
        default_widget = LabelWidget()
        self.assertEqual(default_widget.model, Tag)

    def test_selected_tags(self):
        widget = LabelWidget()
        return_list = widget.tag_list([t.name for t in self.article.tags.all()])
        self.assertEqual(
            ["Python"], [tag[0] for tag in return_list if tag[1] == "selected taggit-tag"]
        )
        self.assertEqual(
            ["Django", "Advanced Computering"],
            [tag[0] for tag in return_list if tag[1] == "taggit-tag"],
        )

    def test_custom_selected_tags(self):
        widget = LabelWidget(model=MyCustomTag)
        return_list = widget.tag_list([t.name for t in self.post.tags.all()])
        self.assertEqual(
            ["Coffee"], [tag[0] for tag in return_list if tag[1] == "selected taggit-tag"]
        )
        self.assertEqual(["tea", u"À bientôt"], [tag[0] for tag in return_list if tag[1] == "taggit-tag"])

    def test_render_new(self):
        """Render method shouldn't error out with missing or string tags"""
        widget = LabelWidget(model=MyCustomTag)
        widget.render("tags", None, attrs={"id": u"id_tags"})
        widget.render("tags", "'My Tag', 'Another tag'", attrs={"id": u"id_tags"})

    def test_render_escapes_tag_names(self):
        """Tag names are user input and must not be able to inject markup"""
        MyCustomTag.objects.create(name="<script>alert(1)</script>", slug="xss-body")
        MyCustomTag.objects.create(name="x' onmouseover='alert(1)", slug="xss-attr")
        html = LabelWidget(model=MyCustomTag).render(
            "tags", None, attrs={"id": u"id_tags"}
        )
        self.assertNotIn("<script>", html)
        self.assertNotIn("' onmouseover='", html)
        self.assertIn("&lt;script&gt;alert(1)&lt;/script&gt;", html)
        # Ordinary markup is still rendered as markup
        self.assertIn("<li data-tag-name='Coffee' class='taggit-tag'>Coffee</li>", html)
