from django.db import migrations, models
import django.core.validators


class Migration(migrations.Migration):

    dependencies = [
        ('stories', '0001_initial'),
    ]

    operations = [
        migrations.AddField(
            model_name='story',
            name='video',
            field=models.FileField(
                blank=True,
                help_text='Story video file',
                null=True,
                upload_to='stories/videos/',
                validators=[
                    django.core.validators.FileExtensionValidator(
                        allowed_extensions=['mp4', 'mov', 'avi', 'mkv', 'webm']
                    )
                ],
            ),
        ),
        migrations.AlterField(
            model_name='story',
            name='image',
            field=models.ImageField(
                blank=True,
                help_text='Story image file',
                null=True,
                upload_to='stories/',
            ),
        ),
    ]
