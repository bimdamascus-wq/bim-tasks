import runpy


def test_tg_directory_self_check():
    runpy.run_module('app.tg_directory', run_name='__main__')  # asserts inside: join/leave/admins/count/employee link
