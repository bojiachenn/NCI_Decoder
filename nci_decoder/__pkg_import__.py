import vendor_registry


def tbl_import(vendor, model):
	return vendor_registry.load(vendor_registry.resolve(vendor).table_module)