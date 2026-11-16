#pragma once

#define CLIENT_ID "esp32_relay"
#define STATE_TOPIC "esp32/relay"
#define COMMAND_TOPIC "esp32/relay/set"
#define STATE_FIELD "state"
#define STATE_ON "ON"
#define STATE_OFF "OFF"
#define STATE_FORMAT "{\"state\": \"%s\"}"
