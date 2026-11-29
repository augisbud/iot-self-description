# TD to HA MQTT Discovery mapping

The translator uses only this table (`protocol.md`, section 13). We write the table from the two specifications before the first corpus run.

Sources:

- W3C, Web of Things (WoT) Thing Description 1.1, Recommendation, 2023-12-05: <https://www.w3.org/TR/wot-thing-description11/>
- Home Assistant MQTT integration, documentation for 2026.11: <https://www.home-assistant.io/integrations/mqtt/> and the pages of each MQTT platform

## 1. Loss

The description level of `protocol.md`, section 13, checks five aspects of each affordance:

| Aspect | TD terms |
|---|---|
| Type | `type`, `@type` is not included |
| Unit | `unit` |
| Limits | `minimum`, `maximum`, `exclusiveMinimum`, `exclusiveMaximum`, `multipleOf`, `minLength`, `maxLength`, `pattern`, `minItems`, `maxItems` |
| Values | `enum`, `const` |
| Direction | `readOnly`, `writeOnly`, and for an action, `input` and `output` |

An affordance translates with no loss if the HA configuration can express each aspect that the TD gives. Other terms (`title`, `description`, `default`, `format`, `observable`, `safe`, `idempotent`) do not change the result. We record them in the report.

If the HA configuration expresses an aspect only in part, the result is "partial". If no HA platform takes the affordance, the result is "lost".

## 2. Direction of a property

TD 1.1, section 5.4: the default of `readOnly` and `writeOnly` is `false`. A property with no `readOnly` term is writable.

| `readOnly` | `writeOnly` | Direction |
|---|---|---|
| `true` | `false` | read |
| `false` | `true` | write |
| `false` | `false` | read and write |

## 3. Properties

| TD property | Direction | HA platform | HA options from the TD | Result |
|---|---|---|---|---|
| `boolean` | read | `binary_sensor` | `value_template` changes `true` to `ON` and `false` to `OFF` | no loss |
| `boolean` | read and write, write | `switch` | `payload_on` `true`, `payload_off` `false`, state as for `binary_sensor` | no loss |
| `number`, `integer` | read | `sensor` | `unit_of_measurement`, `state_class` `measurement`. `integer`: `suggested_display_precision` 0. | no loss. Partial if the TD gives a limit. |
| `number`, `integer` | read and write, write | `number` | `min`, `max`, `step` from `multipleOf`, `unit_of_measurement`, `mode` `box`. With no `multipleOf`: `step` 1 for `integer`, 0.001 for `number`. | no loss. Partial with `exclusiveMinimum`, `exclusiveMaximum`, or `multipleOf` less than 0.001. |
| `string` with `enum` | read | `sensor`, `device_class` `enum` | `options` | no loss |
| `string` with `enum` | read and write, write | `select` | `options` | no loss |
| `string`, no `enum` | read | `sensor` | none | no loss. Partial if the TD gives a limit. |
| `string`, no `enum` | read and write, write | `text` | `min`, `max`, `pattern` | no loss. Partial if `maxLength` is more than 255. |
| `const` on a simple type | read | as for its type | the value is the only state | no loss |
| flat `object` | each field | one platform for each field, as in the rows above | `value_template` for the field. For a write, `command_template` makes `{"<field>": <value>}`. | the worst result of its fields |
| other `object` | read | `sensor` | `json_attributes_topic`, state is the number of fields | partial |
| `array` | read | `sensor` | `json_attributes_topic`, state is the number of items | partial |
| `object`, `array` | read and write, write | none | | lost |
| no `type` | any | none | | lost |

A flat object is an `object` with `properties`, where each field is a simple type: `boolean`, `number`, `integer`, or `string` with `enum`.

For each write platform, `command_template` sends the value as JSON, because the default content type of a TD form is `application/json`.

If the HA platform has no state (`write` direction), the translator sets `optimistic` to `true`.

If the TD has no `minimum` or no `maximum` for a `number` platform, the translator sets `min` -1e9 or `max` 1e9. The HA defaults (`min` 1, `max` 100, `step` 1) would add limits that the TD does not give. 0.001 is the smallest `step` that HA accepts.

A unit on a `boolean` or `string`, and an `enum` on a `boolean`, `number` or `integer`, have no place in HA. The result is partial.

## 4. Actions

| TD action | HA platform | HA options from the TD | Result |
|---|---|---|---|
| no `input` | `button` | `payload_press` `{}` | no loss |
| `input` of the type `boolean`, `number`, `integer` or `string` | the write platform of that type in section 3, `optimistic` `true` | as in section 3 | as in section 3 |
| `input` of the type `object` or `array` | none | | lost |
| any `output` | none | | partial for an action that HA takes, else lost |

## 5. Events

HA has two platforms for an event: `event` and `device_automation` (device trigger). The translator uses `event` only, because it can keep the event data as attributes.

| TD event `data` | HA options from the TD | Result |
|---|---|---|
| none | `event_types` [the event name] | no loss |
| `string` with `enum` | `event_types` from `enum` | no loss |
| `boolean`, `number`, `integer`, `string`, `object`, `array` | `event_types` [the event name]. The data is an attribute. | no loss if the data has no unit, limit or `enum`. Partial if it does. |

The `value_template` makes `{"event_type": "<name>", "data": <payload>}`.

## 6. Units

The TD `unit` is a string. TD 1.1 recommends a term from a known vocabulary, for example `om:degreeCelsius`. HA accepts any string, but a `device_class` accepts only its own units.

| TD `unit` | HA `unit_of_measurement` |
|---|---|
| `om:degreeCelsius`, `celsius`, `°C` | `°C` |
| `om:degreeFahrenheit`, `fahrenheit`, `°F` | `°F` |
| `om:kelvin`, `kelvin`, `K` | `K` |
| `om:percent`, `percent`, `%` | `%` |
| other | the same string |

The translator copies a unit that is not in the table as it is. This is not a loss: HA shows the same unit.

## 7. Semantic annotations

The translator sets `device_class` only from `@type` on the property or field. It does not guess the class from the unit or the name.

| `@type` | HA |
|---|---|
| `saref:Temperature` | `device_class` `temperature` |
| `saref:Humidity` | `device_class` `humidity` |
| `saref:OnOffState` on a `string` with an `enum` of two values | `switch`. The value `on` (any case) is `state_on`, the other is `state_off`. |

The prefix `saref:` is `https://w3id.org/saref#`. TD 1.1 uses SAREF in its examples (section 1.1, Example 2). If the unit is not valid for the class, the translator does not set the class.

## 8. Thing and forms

| TD | HA |
|---|---|
| `id` | `device.identifiers`, the base of `unique_id` |
| `title` | `device.name` |
| affordance name | `object_id` and the entity name |
| affordance or field `title` | the entity name, if present |
| MQTT form, `op` `readproperty` or `observeproperty` | `state_topic` |
| MQTT form, `op` `writeproperty` or `invokeaction` | `command_topic` |
| MQTT form, `op` `subscribeevent` | `state_topic` of the `event` |

The output format is the one that Zigbee2MQTT publishes (`measurements/discovery-Z.txt`): one retained message for each entity on `homeassistant/<platform>/<thing>/<entity>/config`, with `origin.name` `iot-self-description-gateway`.

A relative `href` starts from the TD `base`. The topic comes from `mqv:filter` (read) or `mqv:topic` (write), as in the W3C MQTT binding template. If the form has no such term, the topic is the path of `href`, as node-wot reads it. Our own TDs give both. If a form has no `op`, the translator uses the TD 1.1 defaults.

The protocol level of `protocol.md`, section 13, is "yes" if the affordance has a form with the scheme `mqtt` or `mqtts`. If it is "no", the translator does not publish the affordance. The description level does not change.

## 9. Cases that the table does not settle

We added this section after the corpus run (2026-11-29, `protocol.md`, section 15). The blind check of the sample found five cases that sections 1 to 8 do not settle (`corpus/results/check.md`). The translator reads them as this table shows. The blind rater read them the same way. We did not change the translator.

| Case | Example in the corpus | Reading of the translator | Other reading |
|---|---|---|---|
| 1. The term `enums` | Fujitsu ECHONET Lite TDs | `enums` is not a TD 1.1 term, so the translator ignores it. | `enums` is `enum`. |
| 2. A data schema on the action or event, not in `input` or `data` | Intel-OCF `on` and `off`, TUM SenseHAT joystick events | The action has no input, and the event has no data. | The schema terms of the affordance are its `input` or `data`. |
| 3. `uriVariables` | Siemens coffee machine `makeDrink` | The translator ignores `uriVariables`. | HA cannot express `uriVariables`, so the result is partial. |
| 4. `readOnly` only on nested fields | TUM daylight sensor `sensorInformation` | Only the top-level direction counts. | If a field is read-only, the object is read-only. |
| 5. A plain `string` field in an object | objects with an `id` field | Only a `string` with `enum` is a simple field, so the object is not flat. | A plain `string` field is a simple field. |

`corpus/results/sensitivity.md` gives the H3 values for each other reading. In each reading, the simple-type share stays below 90 %. Reading 5 moves the second group in total from 45.1 % to 53.8 %.
