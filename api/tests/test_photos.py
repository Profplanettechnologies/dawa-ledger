"""Dawa Ledger tests: delivery note photos."""
import io

import pytest

from tests.factories import make_batch, make_medicine

JPEG = b'\xff\xd8\xff\xe0' + b'photo' * 20  # starts like a JPEG
URL = '/api/batches/TB1/photo'


@pytest.fixture
def folder(app, session, tmp_path, monkeypatch):  # and batch TB1
    make_batch(session, make_medicine(session), batch_no='TB1')
    monkeypatch.setitem(app.config, 'UPLOAD_FOLDER', str(tmp_path))
    return tmp_path  # a new, empty folder for each test


def photo(data: bytes, name='IMG_0001.jpg'):
    return {'photo': (io.BytesIO(data), name)}  # acts like a file


def test_photo_is_saved_and_served(client, folder):
    response = client.post(URL, data=photo(JPEG))
    [saved] = folder.iterdir()  # exactly one file
    assert saved.read_bytes() == JPEG
    image = client.get(response.json['photo_url'])
    assert image.mimetype == 'image/jpeg'
    assert image.get_data() == JPEG


def test_too_big_is_413(client, folder):
    big = JPEG + bytes(2 * 1024 * 1024)  # just over 2 MB
    response = client.post(URL, data=photo(big))
    assert response.status_code == 413
    assert list(folder.iterdir()) == []  # nothing saved


def test_html_named_jpg_is_400(client, folder):
    response = client.post(URL, data=photo(b'<p>hi</p>', 'note.jpg'))
    assert response.json['details'] == [
        {'field': 'photo', 'message': 'Send a JPEG or PNG photo'}]
    assert list(folder.iterdir()) == []


def test_no_file_is_400(client, folder):
    response = client.post(URL, data={})
    assert response.status_code == 400
