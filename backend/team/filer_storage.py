
import os


def filer_upload_to(instance, filename):
    if instance.folder_id:
        return os.path.join(
            instance.folder.name,
            filename,
        )

    return filename