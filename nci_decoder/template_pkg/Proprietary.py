import fields
import template_pkg.__table__ as NFC_table

handler = fields.handler(lambda vendor, model: NFC_table)

# Proprietary messages are inherently vendor-specific - there's no forum
# baseline to delegate to here, unlike NCI_Core.py/RF_Management.py/
# NFCEE_Management.py. Functions here are plain (raw) handlers, registered
# directly under __ctrl__.py's "Proprietary" GID dict by OID (see
# Nxp_pkg/__ctrl__.py's "Proprietary" section and Nxp_pkg/Proprietary.py for
# a real, currently-dispatched example of this shape).
#
# The two functions below are illustrative only (not registered in
# __ctrl__.py's tbl_nci_ctrl["Proprietary"] by default) - replace or remove
# them once this chip's actual proprietary command set is documented.


@handler
def NCI_PROPRIETARY_ACT_CMD(r):
    print("  * Status:", NFC_table.tbl_status_codes.get(r.hex(), "Forbidden"))


@handler
def NCI_PROPRIETARY_ACT_RSP(r):
    print("  * Status:", NFC_table.tbl_status_codes.get(r.hex(), "Forbidden"))
    r.show("  * FW_Build_Nb", 4)
