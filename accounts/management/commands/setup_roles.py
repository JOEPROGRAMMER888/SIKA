from django.contrib.auth.models import Group, Permission
from django.core.management.base import BaseCommand

# group -> app -> model -> allowed actions
GROUPS = {
    "Program Staff": {
        "youth": {"youthprofile": ["view", "add", "change"]},
        "programs": {
            "program": ["view", "add", "change"],
            "enrollment": ["view", "add", "change"],
        },
        "accounts": {"user": ["view"]},
    },
    "Finance": {
        # Donation permissions get added here when we build M-Pesa donations.
        "programs": {"program": ["view"], "enrollment": ["view"]},
    },
    "Content Editor": {
        # News/story permissions get added here when we build the website.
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
                        perms.append(
                            Permission.objects.get(
                                content_type__app_label=app,
                                codename=f"{action}_{model}",
                            )
                        )
            group.permissions.set(perms)
            self.stdout.write(self.style.SUCCESS(f"{group_name}: {len(perms)} permissions"))
