#!/usr/bin/env python3

import os
import sys

from yoda_eus import app

application = app.create_app(config_filename="/var/www/extuser/flask.cfg", enable_api=False)
