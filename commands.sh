source /home/samuelbarata/netprism/.venv/bin/activate
pyinstrument -r html -o /home/samuelbarata/labs/big_clos/output/sysinfo.html /home/samuelbarata/netprism/netprism/main.py --force-terminal -t /home/samuelbarata/labs/big_clos/big_clos.clab.yaml --cert-file /home/samuelbarata/labs/big_clos/clab-20_5/.tls/ca/ca.pem sys-info
