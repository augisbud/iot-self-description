#!/usr/bin/env python3
import json
import re
import sys
from urllib.parse import urljoin, urlparse

PREFIX = "homeassistant"
ORIGIN = {"name": "iot-self-description-gateway"}
SIMPLE = {"boolean", "number", "integer"}
NUMERIC_LIMITS = ("minimum", "maximum", "exclusiveMinimum", "exclusiveMaximum", "multipleOf")
STRING_LIMITS = ("minLength", "maxLength", "pattern")
ARRAY_LIMITS = ("minItems", "maxItems")
LIMITS = NUMERIC_LIMITS + STRING_LIMITS + ARRAY_LIMITS
NUMBER_MIN, NUMBER_MAX = -1e9, 1e9

UNITS = {
    "om:degreeCelsius": "°C", "celsius": "°C", "°C": "°C",
    "om:degreeFahrenheit": "°F", "fahrenheit": "°F", "°F": "°F",
    "om:kelvin": "K", "kelvin": "K", "K": "K",
    "om:percent": "%", "percent": "%", "%": "%",
}
DEVICE_CLASSES = {
    "saref:Temperature": ("temperature", {"°C", "°F", "K"}),
    "saref:Humidity": ("humidity", {"%"}),
}
ON_OFF = "saref:OnOffState"


def types_of(schema):
    t = schema.get("@type", [])
    return t if isinstance(t, list) else [t]


def is_simple(schema):
    t = schema.get("type")
    return t in SIMPLE or (t == "string" and "enum" in schema)


def is_flat(schema):
    props = schema.get("properties")
    return schema.get("type") == "object" and bool(props) and all(is_simple(f) for f in props.values())


def direction(schema, parent="rw"):
    if schema.get("readOnly"):
        return "r"
    if schema.get("writeOnly"):
        return "w"
    return parent


def has_aspects(schema):
    found = set()
    stack = [schema]
    while stack:
        s = stack.pop()
        if not isinstance(s, dict):
            continue
        if "unit" in s:
            found.add("unit")
        if any(k in s for k in LIMITS):
            found.add("limits")
        if "enum" in s or "const" in s:
            found.add("values")
        stack.extend((s.get("properties") or {}).values())
        items = s.get("items")
        stack.extend(items if isinstance(items, list) else [items])
        stack.extend(s.get("oneOf") or [])
    return found


def unit_of(schema):
    u = schema.get("unit")
    return None if u is None else UNITS.get(u, u)


def value_template(field):
    return "{{ value_json }}" if field is None else '{{ value_json["%s"] }}' % field


def command_template(field):
    return "{{ value | to_json }}" if field is None else '{"%s": {{ value | to_json }}}' % field


def payload(value, field):
    return json.dumps(value if field is None else {field: value}, ensure_ascii=False)


def simple_entity(schema, d, field):
    t = schema.get("type")
    missing = set()
    opts = {}
    unit = unit_of(schema)
    enum = schema.get("enum")
    if "const" in schema and d != "r":
        missing.add("values")

    if t == "boolean":
        if unit:
            missing.add("unit")
        if enum:
            missing.add("values")
        if d == "r":
            platform = "binary_sensor"
            src = "value_json" if field is None else 'value_json["%s"]' % field
            opts["value_template"] = "{{ 'ON' if %s else 'OFF' }}" % src
        else:
            platform = "switch"
            opts["payload_on"] = payload(True, field)
            opts["payload_off"] = payload(False, field)
            src = "value_json" if field is None else 'value_json["%s"]' % field
            opts["value_template"] = "{{ 'ON' if %s else 'OFF' }}" % src
            opts["state_on"], opts["state_off"] = "ON", "OFF"
        return platform, opts, missing

    if t in ("number", "integer"):
        if enum:
            missing.add("values")
        if unit:
            opts["unit_of_measurement"] = unit
        if d == "r":
            platform = "sensor"
            opts["state_class"] = "measurement"
            if t == "integer":
                opts["suggested_display_precision"] = 0
            if any(k in schema for k in NUMERIC_LIMITS):
                missing.add("limits")
        else:
            platform = "number"
            opts["min"] = schema.get("minimum", NUMBER_MIN)
            opts["max"] = schema.get("maximum", NUMBER_MAX)
            step = schema.get("multipleOf", 1 if t == "integer" else None)
            if step is not None:
                if step < 0.001:
                    missing.add("limits")
                else:
                    opts["step"] = step
            elif t == "number":
                opts["step"] = 0.001
            opts["mode"] = "box"
            if "exclusiveMinimum" in schema or "exclusiveMaximum" in schema:
                missing.add("limits")
            opts["command_template"] = command_template(field)
        opts["value_template"] = value_template(field)
        return platform, opts, missing

    if t == "string":
        if unit:
            missing.add("unit")
        if enum and ON_OFF in types_of(schema) and len(enum) == 2 and d != "r":
            on = next((v for v in enum if str(v).lower() == "on"), None)
            if on is not None:
                off = next(v for v in enum if v != on)
                opts = {
                    "payload_on": payload(on, field),
                    "payload_off": payload(off, field),
                    "state_on": on,
                    "state_off": off,
                    "value_template": value_template(field),
                }
                return "switch", opts, missing
        if enum:
            opts["options"] = [str(v) for v in enum]
            opts["value_template"] = value_template(field)
            if d == "r":
                opts["device_class"] = "enum"
                return "sensor", opts, missing
            opts["command_template"] = command_template(field)
            return "select", opts, missing
        opts["value_template"] = value_template(field)
        if d == "r":
            if any(k in schema for k in STRING_LIMITS):
                missing.add("limits")
            return "sensor", opts, missing
        if "minLength" in schema:
            opts["min"] = schema["minLength"]
        if "maxLength" in schema:
            if schema["maxLength"] > 255:
                missing.add("limits")
            opts["max"] = min(schema["maxLength"], 255)
        if "pattern" in schema:
            opts["pattern"] = schema["pattern"]
        opts["command_template"] = command_template(field)
        return "text", opts, missing

    return None, {}, {"type"}


def set_device_class(platform, opts, schema):
    for t in types_of(schema):
        if t in DEVICE_CLASSES and platform in ("sensor", "number"):
            cls, units = DEVICE_CLASSES[t]
            if opts.get("unit_of_measurement") in units:
                opts["device_class"] = cls


def default_ops(kind, d):
    if kind == "properties":
        ops = []
        if d != "w":
            ops += ["readproperty", "observeproperty"]
        if d != "r":
            ops.append("writeproperty")
        return ops
    return {"actions": ["invokeaction"], "events": ["subscribeevent"]}[kind]


def mqtt_topics(td, kind, aff, d):
    base = td.get("base", "")
    read = write = None
    found = False
    for form in aff.get("forms", []):
        href = form.get("href", "")
        if not urlparse(href).scheme:
            href = base.rstrip("/") + "/" + href.lstrip("/") if urlparse(base).scheme in ("mqtt", "mqtts") \
                else urljoin(base, href)
        url = urlparse(href)
        if url.scheme not in ("mqtt", "mqtts"):
            continue
        found = True
        ops = form.get("op", default_ops(kind, d))
        ops = ops if isinstance(ops, list) else [ops]
        path = url.path.lstrip("/")
        if any(o in ("readproperty", "observeproperty", "subscribeevent") for o in ops):
            read = read or form.get("mqv:filter") or path or None
        if any(o in ("writeproperty", "invokeaction") for o in ops):
            write = write or form.get("mqv:topic") or path or None
    return found, read, write


def slug(text):
    return re.sub(r"[^a-zA-Z0-9_-]", "_", str(text)).strip("_") or "thing"


class Thing:
    def __init__(self, td):
        self.td = td
        self.node = slug(td.get("id") or td.get("title"))
        self.device = {"identifiers": [td.get("id") or self.node], "name": td.get("title", self.node)}
        self.messages = {}
        self.report = []

    def add(self, platform, object_id, name, opts, state, command):
        cfg = dict(opts)
        if state:
            cfg["state_topic"] = state
        if command:
            cfg["command_topic"] = command
        elif platform in ("number", "select", "text", "switch", "button"):
            return False
        if platform in ("number", "select", "text", "switch") and not state:
            cfg["optimistic"] = True
        if platform in ("sensor", "binary_sensor", "event") and not state:
            return False
        uid = "%s_%s" % (self.node, object_id)
        cfg.update({
            "default_entity_id": "%s.%s" % (platform, uid),
            "device": self.device,
            "name": name,
            "object_id": uid,
            "origin": ORIGIN,
            "unique_id": uid,
        })
        topic = "%s/%s/%s/%s/config" % (PREFIX, platform, self.node, slug(object_id))
        self.messages[topic] = cfg
        return True

    def result(self, name, kind, group, missing, protocol, lost=False):
        if lost:
            level = "lost"
        else:
            level = "partial" if missing else "no loss"
        self.report.append({
            "affordance": "%s/%s" % (kind, name),
            "group": group,
            "description": level,
            "missing": sorted(missing),
            "protocol": protocol,
        })

    def property(self, name, p):
        d = direction(p)
        protocol, state, command = mqtt_topics(self.td, "properties", p, d)
        t = p.get("type")
        title = p.get("title", name)
        if is_simple(p):
            platform, opts, missing = simple_entity(p, d, None)
            set_device_class(platform, opts, p)
            if protocol:
                self.add(platform, slug(name), title, opts, state, command)
            self.result(name, "properties", "simple", missing, protocol)
        elif is_flat(p):
            missing = set()
            for field, f in p["properties"].items():
                fd = direction(f, d)
                platform, opts, m = simple_entity(f, fd, field)
                set_device_class(platform, opts, f)
                missing |= m
                if protocol:
                    self.add(platform, "%s_%s" % (slug(name), slug(field)), f.get("title", field), opts,
                             state if fd != "w" else None, command if fd != "r" else None)
            self.result(name, "properties", "object-flat", missing, protocol)
        elif t in ("object", "array"):
            if d != "r":
                self.result(name, "properties", t, {"type"}, protocol, lost=True)
                return
            opts = {
                "value_template": "{{ value_json | length }}",
                "json_attributes_topic": state,
                "json_attributes_template": "{{ value_json | to_json }}" if t == "object"
                else '{{ {"items": value_json} | to_json }}',
            }
            if protocol:
                self.add("sensor", slug(name), title, opts, state, None)
            self.result(name, "properties", t, {"type"} | has_aspects(p), protocol)
        elif t in ("string", "null"):
            platform, opts, missing = simple_entity(p, d, None) if t == "string" else (None, {}, {"type"})
            if platform and protocol:
                self.add(platform, slug(name), title, opts, state, command)
            self.result(name, "properties", "other", missing, protocol, lost=platform is None)
        else:
            self.result(name, "properties", "other", {"type"}, protocol, lost=True)

    def action(self, name, a):
        protocol, _, command = mqtt_topics(self.td, "actions", a, "w")
        title = a.get("title", name)
        extra = {"direction"} if "output" in a else set()
        inp = a.get("input")
        if inp is None:
            if protocol:
                self.add("button", slug(name), title, {"payload_press": "{}"}, None, command)
            self.result(name, "actions", "action-no-input", extra, protocol)
            return
        if is_simple(inp) or inp.get("type") == "string":
            platform, opts, missing = simple_entity(inp, "w", None)
            set_device_class(platform, opts, inp)
            if protocol:
                self.add(platform, slug(name), title, opts, None, command)
            self.result(name, "actions", "action-input", missing | extra, protocol)
            return
        self.result(name, "actions", "action-input", {"type"} | extra, protocol, lost=True)

    def event(self, name, e):
        protocol, state, _ = mqtt_topics(self.td, "events", e, "r")
        title = e.get("title", name)
        data = e.get("data")
        if data is None:
            types, tmpl, missing = [name], '{{ {"event_type": "%s"} | to_json }}' % name, set()
        elif data.get("type") == "string" and "enum" in data:
            types = [str(v) for v in data["enum"]]
            tmpl = '{{ {"event_type": value_json} | to_json }}'
            missing = has_aspects(data) - {"values"}
        else:
            types = [name]
            tmpl = '{{ {"event_type": "%s", "data": value_json} | to_json }}' % name
            missing = has_aspects(data)
        if protocol:
            self.add("event", slug(name), title, {"event_types": types, "value_template": tmpl}, state, None)
        self.result(name, "events", "event", missing, protocol)


def translate(td):
    thing = Thing(td)
    for name, p in (td.get("properties") or {}).items():
        thing.property(name, p)
    for name, a in (td.get("actions") or {}).items():
        thing.action(name, a)
    for name, e in (td.get("events") or {}).items():
        thing.event(name, e)
    return thing.messages, thing.report


def main():
    for path in sys.argv[1:]:
        with open(path, encoding="utf-8") as f:
            messages, report = translate(json.load(f))
        print(json.dumps({"file": path, "messages": messages, "report": report}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
