import os
from licenses import LIBRARIES, IMAGES, normalise, required_packages, missing_licences

REQUIREMENTS = os.path.join(os.path.dirname(__file__), "..", "requirements.txt")


def read_requirements():
    with open(REQUIREMENTS, encoding="utf-8") as f:
        return f.read()


# F16a: every library is credited
def test_every_required_package_has_a_licence():
    assert missing_licences(read_requirements()) == []

def test_a_new_package_without_a_licence_is_caught():
    assert missing_licences("pywebio==1.8.4\nsome-new-library==1.0\n") == ["some-new-library"]

def test_no_library_is_listed_twice():
    names = [normalise(name) for name, _, _ in LIBRARIES]
    assert len(names) == len(set(names))

def test_every_library_says_what_it_is_for_and_its_licence():
    assert all(used_for.strip() and licence.strip() for _, used_for, licence in LIBRARIES)

# F16b: every image is credited
def test_every_image_has_a_source_and_licence():
    assert all(len(image) == 3 and image[1].strip() and image[2].strip() for image in IMAGES)

# Reading requirements.txt correctly
def test_versions_blank_lines_and_comments_are_ignored():
    assert required_packages("# libraries\npywebio==1.8.4\n\nTyping_Extensions==4.16.0\n") == \
        ["pywebio", "typing-extensions"]
