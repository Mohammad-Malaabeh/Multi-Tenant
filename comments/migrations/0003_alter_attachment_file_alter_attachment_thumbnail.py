                                               

import config.setting.dev
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("comments", "0002_initial"),
    ]

    operations = [
        migrations.AlterField(
            model_name="attachment",
            name="file",
            field=models.FileField(
                storage=config.setting.dev.LocalPrivateStorage(),
                upload_to="attachments/%Y/%m/%d/",
                verbose_name="File",
            ),
        ),
        migrations.AlterField(
            model_name="attachment",
            name="thumbnail",
            field=models.ImageField(
                blank=True,
                null=True,
                storage=config.setting.dev.LocalPrivateStorage(),
                upload_to="thumbnails/%Y/%m/%d/",
            ),
        ),
    ]
