"""F16 Licenses page (Bruk). Uses Erin's role guard and page layout from auth.py."""
from pywebio.output import put_html, put_table, put_text, put_link

from auth import require_role, page
from licenses import LIBRARIES, IMAGES


@require_role("organiser", "admin")
def licenses_page():
    with page("Licenses", "Licenses"):
        put_html("<div class='subtle'>Open-source libraries and images used in this app</div>")
        put_table([["Library", "Used for", "Licence"]] + [
            [put_link(name, f"https://pypi.org/project/{name}/", new_window=True), used_for, licence]
            for name, used_for, licence in LIBRARIES
        ])
        put_html("<h4 style='margin-top:26px;'>Images</h4>")
        if IMAGES:
            put_table([["Image", "Source", "Licence"]] + [list(image) for image in IMAGES])
        else:
            put_text("No images are used yet.")
