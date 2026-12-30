#pragma once
#include <Arduino.h>
#include "phm_engine.h"

void     blackbox_init(void);
bool     blackbox_dump_snapshot(const phm_snapshot_t *snap, const char *reason_zh);
uint32_t blackbox_get_saved_count(void);
void     blackbox_get_last_file(char *out, size_t max_len);
String   blackbox_list_json(void);
