# FarmGate menu data

Stock levels for the FarmGate Store page on enigmafarms.ca. The page reads
`stock.json` from this repository each time it loads. If the file can't be
reached, the page shows the menu saved on the page itself.

Updated every morning before opening from Cova (location 385201).

- `menu-map.json`: each menu row ("size|name") mapped to its Cova SKU and catalog product id.
- `build.py`: turns a Cova export (SKU, quantity, pre tax price) into `stock.json`.
- `stock.json`: what the page reads. Each item is [stock level 0 to 3, tax in price or null].

To add a product to the menu, add the row on the Squarespace page and add its key here in `menu-map.json`.
