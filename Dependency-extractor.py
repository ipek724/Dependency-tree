import os
import xml.etree.ElementTree as ET
import re
import csv

# تعریف پروژه‌های اصلی
MAIN_PROJECTS = [
    "Core",
    "internet_bank_responsive",
    "ModernGateway",
    "pars-backend",
    "UI"
]

SOURCE_ROOT = "C:\\Source"
NS = {'m': 'http://maven.apache.org/POM/4.0.0'}

# کش پراپرتی‌ها و اطلاعات پروژه‌ها
properties_cache = {}
project_metadata = {}  # key = groupId:artifactId → {projectName, artifactId, groupId, version}


def extract_properties_and_metadata(pom_path):
    try:
        tree = ET.parse(pom_path)
        root = tree.getroot()
        project_dir = os.path.dirname(pom_path)

        def get_text(elem, path):
            el = elem.find(path, NS)
            return el.text.strip() if el is not None and el.text else ""

        gid = get_text(root, "m:groupId") or get_text(root, "m:parent/m:groupId")
        aid = get_text(root, "m:artifactId")
        ver = get_text(root, "m:version") or get_text(root, "m:parent/m:version")

        props = {}
        props_node = root.find("m:properties", NS)
        if props_node is not None:
            for child in props_node:
                tag = re.sub(r"\{.*\}", "", child.tag)
                props[tag] = child.text.strip() if child.text else ""

        # پراپرتی‌های parent
        parent_node = root.find("m:parent", NS)
        if parent_node is not None:
            rel_path_node = parent_node.find("m:relativePath", NS)
            rel_path = rel_path_node.text.strip() if rel_path_node is not None else "../pom.xml"
            parent_path = os.path.abspath(os.path.join(project_dir, rel_path))
            if os.path.isfile(parent_path):
                parent_props, _, _ = extract_properties_and_metadata(parent_path)
                props = {**parent_props, **props}
                if not gid:
                    gid = get_text(parent_node, "m:groupId")
                if not ver:
                    ver = get_text(parent_node, "m:version")

        properties_cache[pom_path] = props
        resolved_ver = resolve_property(ver, props)
        project_metadata[f"{gid}:{aid}"] = {
            "projectName": get_project_root_name(pom_path),
            "groupId": gid,
            "artifactId": aid,
            "version": resolved_ver
        }

        return props, gid, aid
    except Exception as e:
        print(f"[ERROR] parsing {pom_path}: {e}")
        return {}, "", ""


def resolve_property(value, props):
    if value and "${" in value:
        matches = re.findall(r"\$\{([^}]+)\}", value)
        for match in matches:
            real_value = props.get(match, "")
            value = value.replace(f"${{{match}}}", real_value)
    return value


def get_project_root_name(path):
    path_parts = os.path.normpath(path).split(os.sep)
    for proj in MAIN_PROJECTS:
        if proj in path_parts:
            return proj
    return "UNKNOWN"


def scan_all_modules_and_build_metadata():
    for root, dirs, files in os.walk(SOURCE_ROOT):
        if "pom.xml" in files:
            pom_path = os.path.join(root, "pom.xml")
            extract_properties_and_metadata(pom_path)


def extract_all_dependencies():
    result = []
    for root, dirs, files in os.walk(SOURCE_ROOT):
        if "pom.xml" not in files:
            continue

        pom_path = os.path.join(root, "pom.xml")
        try:
            tree = ET.parse(pom_path)
            root_elem = tree.getroot()
            props = properties_cache.get(pom_path, {})

            pgid = root_elem.findtext("m:groupId", namespaces=NS) or root_elem.findtext("m:parent/m:groupId", namespaces=NS)
            paid = root_elem.findtext("m:artifactId", namespaces=NS)
            pver = root_elem.findtext("m:version", namespaces=NS) or root_elem.findtext("m:parent/m:version", namespaces=NS)
            resolved_ver = resolve_property(pver, props)
            project_key = f"{pgid}:{paid}"
            pname = project_metadata.get(project_key, {}).get("projectName", get_project_root_name(pom_path))

            for dep in root_elem.findall("m:dependencies/m:dependency", NS):
                dg = dep.find("m:groupId", NS)
                da = dep.find("m:artifactId", NS)
                dv = dep.find("m:version", NS)

                dep_gid = dg.text.strip() if dg is not None else ""
                dep_aid = da.text.strip() if da is not None else ""
                dep_ver = resolve_property(dv.text.strip(), props) if dv is not None else ""

                dep_key = f"{dep_gid}:{dep_aid}"
                dep_project_name = project_metadata.get(dep_key, {}).get("projectName", "UNKNOWN")

                result.append({
                    "project_name": pname,
                    "artifact_id": paid,
                    "group_id": pgid,
                    "version": resolved_ver,
                    "project_name_dependency": dep_project_name,
                    "artifact_id_dependency": dep_aid,
                    "group_id_dependency": dep_gid,
                    "version_dependency": dep_ver
                })

        except Exception as e:
            print(f"[ERROR] dependency parsing in {pom_path}: {e}")
    return result


def save_to_csv(data, output_file):
    with open(output_file, mode="w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=[
            "project_name",
            "artifact_id",
            "group_id",
            "version",
            "project_name_dependency",
            "artifact_id_dependency",
            "group_id_dependency",
            "version_dependency"
        ])
        writer.writeheader()
        writer.writerows(data)


# اجرای اصلی
if __name__ == "__main__":
    scan_all_modules_and_build_metadata()
    deps = extract_all_dependencies()
    save_to_csv(deps, "dependencies_clean.csv")

