from django.contrib.auth.models import Group, Permission
from django.core.management.base import BaseCommand

ALL = ["view", "add", "change", "delete"]
EDIT = ["view", "add", "change"]

GROUPS = {
    "Program Staff": {
        "youth": {"youthprofile": EDIT},
        "programs": {"program": EDIT, "enrollment": EDIT},
        "events": {"event": EDIT, "eventregistration": EDIT},
        "mentorship": {"mentor": EDIT, "mentorshipmatch": EDIT, "sessionlog": EDIT},
        "accounts": {"user": ["view"]},
    },
    "Finance": {
        "programs": {"program": ["view"], "enrollment": ["view"]},
        "donations": {"donation": EDIT},
    },
    "Content Editor": {
        "content": {"post": ALL},
    },
}


class Command(BaseCommand):
    help = "Create SIKA staff groups and assign their permissions"

    def handle(self, *args, **options):
        for group_name, apps in GROUPS.items():
            group, _ = Group.objects.get_or_create(name=group_name)
            perms = []
            for app, models in apps.items():
                for model, actions in models.items():
                    for action in actions:
                        perms.append(Permission.objects.get(
                            content_type__app_label=app, codename=f"{action}_{model}"))
            group.permissions.set(perms)
            self.stdout.write(self.style.SUCCESS(f"{group_name}: {len(perms)} permissions"))
