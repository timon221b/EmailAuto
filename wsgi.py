import sys
path = '[PATH]'  # eg:- /home/user-name/Email1
if path not in sys.path:
    sys.path.append(path)

from webbot import app as application