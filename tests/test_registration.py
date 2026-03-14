import pytest
import sqlite3
import os
from registration.registration import create_db, add_user, authenticate_user, display_users

@pytest.fixture(scope="module")
def setup_database():
    """Testlerden önce veri tabanını oluşturmak ve testlerden sonra temizlemek için kullanılan test düzeneği."""
    create_db()
    yield
    try:
        os.remove('users.db')
    except PermissionError:
        pass

@pytest.fixture
def connection():
    """Test sırasında veri tabanı bağlantısı oluşturur ve testten sonra bağlantıyı kapatır."""
    conn = sqlite3.connect('users.db')
    yield conn
    conn.close()


def test_create_db(setup_database, connection):
    """Veri tabanı ve 'users' tablosunun oluşturulmasını test eder."""
    cursor = connection.cursor()
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='users';")
    table_exists = cursor.fetchone()
    assert table_exists, "'users' tablosu veri tabanında bulunmalıdır."

def test_add_new_user(setup_database, connection):
    """Yeni bir kullanıcının eklenmesini test eder."""
    add_user('testuser', 'testuser@example.com', 'password123')
    cursor = connection.cursor()
    cursor.execute("SELECT * FROM users WHERE username='testuser';")
    user = cursor.fetchone()
    assert user, "Kullanıcı veri tabanına eklenmiş olmalıdır."

# İşte yazabileceğiniz bazı testler:


def test_same_username():
    x = add_user('x', 'a@a', 'x123')
    y = add_user('x', 'a@a', 'x123')
    assert y!=True, "Ayni kullanici adiyla iki kisi ekleyebildik"
    #assert not y

def test_check_user():
    x = add_user('abc', 'abc@abc', 'abc234')
    y = authenticate_user('abc','abc234')
    assert y,'giris yapilmadi'


def test_check_not_exist_user():
    x = add_user('abc', 'abc@abc', 'abc234')
    y = authenticate_user('uf','uf234')
    assert not y,'olmayan kullanici ile giris bassarili'



def test_check_password():
    x = add_user('abc', 'abc@abc', 'abc234')
    y = authenticate_user('abc','uf234')
    assert not y,'farkli sifre ile giris yapildi'


def test_display_users(setup_database, capsys):
    """Kullanıcı listesinin doğru şekilde görüntülenmesini test etme."""
    add_user('displaytest', 'displaytest@example.com', 'password123')
    display_users()
    captured = capsys.readouterr()
    assert 'displaytest' in captured.out, "Ekran çıktısında kullanıcı adları yer almalıdır"
    assert 'password123' not in captured.out, "Şifreler görüntülenmemelidir"

