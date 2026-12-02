"""Configure only the isolated image/container's Openbox defaults."""
from pathlib import Path
import xml.etree.ElementTree as ET

path=Path('/etc/xdg/openbox/rc.xml')
tree=ET.parse(path)
root=tree.getroot()
root.find('.//{*}theme/{*}name').text='JR'
root.find('.//{*}margins/{*}bottom').text='52'
tree.write(path,encoding='utf-8',xml_declaration=True)
