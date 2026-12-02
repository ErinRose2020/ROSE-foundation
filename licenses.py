"""F16: credits and licences for the libraries and images the app uses."""

# (package name as in requirements.txt, what it is used for, licence)
LIBRARIES = [
    ("pywebio", "Builds the web pages", "MIT"),
    ("tornado", "Web server that runs PyWebIO", "Apache-2.0"),
    ("user-agents", "Dependency of PyWebIO (detects the browser)", "MIT"),
    ("ua-parser", "Dependency of user-agents", "Apache-2.0"),
    ("ua-parser-builtins", "Dependency of ua-parser", "Apache-2.0"),
    ("qrcode", "Creates QR codes", "BSD"),
    ("pillow", "Image support for qrcode", "MIT-CMU"),
    ("pytest", "Runs the automated tests", "MIT"),
    ("pluggy", "Dependency of pytest", "MIT"),
    ("iniconfig", "Dependency of pytest", "MIT"),
    ("packaging", "Dependency of pytest", "Apache-2.0 OR BSD-2-Clause"),
    ("Pygments", "Dependency of pytest (colours test output)", "BSD-2-Clause"),
    ("exceptiongroup", "Dependency of pytest", "MIT"),
    ("tomli", "Dependency of pytest", "MIT"),
    ("typing_extensions", "Dependency of other libraries", "PSF-2.0"),
]

# (file name, where it came from, licence). Add every image here before using it in the app.
IMAGES = []


def normalise(name):
    """'Typing_Extensions' and 'typing-extensions' count as the same package."""
    return name.strip().lower().replace("_", "-").replace(".", "-")


def required_packages(requirements_text):
    """Package names from requirements.txt, ignoring versions, blank lines and comments."""
    names = []
    for line in requirements_text.splitlines():
        line = line.split("#")[0].strip()
        if line:
            names.append(normalise(line.split("==")[0].split(">=")[0]))
    return names


def missing_licences(requirements_text):
    """Packages in requirements.txt that are not credited in LIBRARIES."""
    listed = {normalise(name) for name, _, _ in LIBRARIES}
    return [name for name in required_packages(requirements_text) if name not in listed]
