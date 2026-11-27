'''
This file is the launcher for local / development use.
'''
from voussoirkit import vlogging
vlogging.earlybird_config()

import argparse
import os
import sys
import werkzeug.serving
werkzeug.serving._log_add_style = False

from voussoirkit import betterhelp
from voussoirkit import flasktools
from voussoirkit import operatornotify
from voussoirkit import pathclass
from voussoirkit import vlogging

log = vlogging.getLogger(__name__, 'etiquette_flask_dev')

import etiquette
import backend

site = backend.site
site.debug = False

def fix_proxied_logging(method):
    def format_request(self, *a, **k):
        self.client_address = self.headers.get('X-Forwarded-For', self.client_address)
        return method(self, *a, **k)
    return format_request

####################################################################################################

def etiquette_flask_launch(
        *,
        localhost_only,
        port,
    ):

    if localhost_only:
        log.info('Setting localhost_only=True')
        site.localhost_only = True

    try:
        backend.common.init_photodb()
    except etiquette.exceptions.NoClosestPhotoDB as exc:
        log.error(exc.error_message)
        log.error('Try `etiquette_cli.py init` to create the database.')
        return 1

    message = f'Starting server on port {port}, pid={os.getpid()}.'
    log.info(message)

    try:
        site.run(
            host='0.0.0.0',
            port=port,
            threaded=True,
            debug=True,
            use_reloader=False,
            request_handler=flasktools.MyWSGIRequestHandler,
        )
        backend.common.P.close()
        return 0
    except KeyboardInterrupt:
        log.info('Goodbye')

    backend.common.P.close()
    return 0

def etiquette_flask_launch_argparse(args):
    return etiquette_flask_launch(
        localhost_only=args.localhost_only,
        port=args.port,
    )

@operatornotify.main_decorator(subject='etiquette_flask_dev', notify_every_line=True)
@vlogging.main_decorator(log=log)
def main(argv):
    parser = argparse.ArgumentParser(
        description='''
        This file is the gevent launcher for local / development use.
        ''',
    )
    parser.add_argument(
        'port',
        nargs='?',
        type=int,
        default=5000,
        help='''
        Port number on which to run the server.
        ''',
    )
    parser.add_argument(
        '--localhost_only',
        '--localhost-only',
        action='store_true',
        help='''
        If this flag is passed, only localhost will be able to access the server.
        Other users on the LAN will be blocked.
        ''',
    )
    parser.set_defaults(func=etiquette_flask_launch_argparse)

    return betterhelp.go(parser, argv)

if __name__ == '__main__':
    raise SystemExit(main(sys.argv[1:]))
