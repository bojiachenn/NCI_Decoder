from nfc_forum_2_0_pkg.__table__ import *

# Only declare a table dict here if this vendor's chip genuinely reads a
# different enum name for that field than the NFC Forum baseline - a
# redeclared name here shadows the imported one of the same name. Most new
# vendor packages need zero overrides to start. Write only the differences:
#     from range_lookup import derive
#     tbl_rf_if = derive(tbl_rf_if, {'80': 'VENDOR_IF'}, drop=['80-FE'])
# see Nxp_pkg/__table__.py for real examples.
