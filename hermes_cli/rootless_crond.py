"""Foreground rootless crond variant backed by pinned Aptible Supercronic.

This is NOT stock ``busybox crond``. No user switching, daemon/background,
syslog or MAILTO parity is provided. SENTRY_DSN, SENTRY_ENVIRONMENT and
SENTRY_RELEASE are stripped from engine/job environment to disable implicit
telemetry (upstream empty flags fall back to inherited values).
Kernel namespace policy is unchanged.
"""
import argparse
import os
import pwd
import stat
import sys
from hermes_cli.confinement import inside_confinement


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("-f", action="store_true", help="foreground (always enabled)")
    parser.add_argument("-l", type=int, choices=range(9), default=8, help="log level 0..8; <=5 enables debug")
    parser.add_argument("-c", default="/var/spool/cron/crontabs", help="current OS user's crontab directory")
    parser.add_argument("-L", metavar="FILE", help="append stdout/stderr to FILE")
    parser.add_argument("-test", action="store_true", help="validate only; do not run jobs")
    args = parser.parse_args(argv)
    try:
        if not inside_confinement():
            raise ValueError("requires native confinement admission")
        uid = os.geteuid()
        name = pwd.getpwuid(uid).pw_name
        config = os.path.abspath(os.path.join(args.c, name))
        info = os.stat(config)
        if not stat.S_ISREG(info.st_mode) or info.st_uid != uid:
            raise ValueError("crontab must be a same-user owned regular file")
        if not os.access(config, os.R_OK, effective_ids=True):
            raise ValueError("crontab is not readable")
        engine = "/usr/bin/supercronic"
        if not stat.S_ISREG(os.stat(engine).st_mode) or not os.access(engine, os.X_OK):
            raise ValueError("pinned Supercronic engine is not executable")
        command = [engine, "-sentry-dsn="]
        if args.l <= 5:
            command.append("-debug")
        if args.test:
            command.append("-test")
        command.append(config)
        if args.L is not None:
            fd = os.open(args.L, os.O_WRONLY | os.O_CREAT | os.O_APPEND | os.O_CLOEXEC, 0o600)
            try:
                os.dup2(fd, 1)
                os.dup2(fd, 2)
            finally:
                if fd > 2:
                    os.close(fd)
        env = dict(os.environ)
        for key in ("SENTRY_DSN", "SENTRY_ENVIRONMENT", "SENTRY_RELEASE"):
            env.pop(key, None)
        os.execve(engine, command, env)
    except (OSError, ValueError, KeyError) as exc:
        print(f"crond: {exc}", file=sys.stderr)
        return 1
