#pragma once
#include <Arduino.h>

#define TWIN_AP_SSID "ATK-PHM-Twin"
#define TWIN_AP_PASS "12345678"

typedef void (*twin_action_cb_t)(const char *action);

void web_twin_init(twin_action_cb_t cb);
void web_twin_handle(void);
