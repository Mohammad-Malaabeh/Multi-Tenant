FROM pgbouncer/pgbouncer:latest

# Copy configuration files as root
USER root
COPY --chmod=644 pgbouncer.ini /etc/pgbouncer/pgbouncer.ini
COPY --chmod=600 userlist.txt /etc/pgbouncer/userlist.txt

# Switch back to pgbouncer user
USER pgbouncer

EXPOSE 6432

CMD ["/usr/bin/pgbouncer", "/etc/pgbouncer/pgbouncer.ini"]
