#include <stdio.h>
#include <stdbool.h>
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
#include "driver/gpio.h"
#define RED_PIN GPIO_NUM_23
#define YELLOW_PIN GPIO_NUM_22
#define GREEN_PIN GPIO_NUM_21
#define BUTTON_PIN GPIO_NUM_18
#define WALK_PIN GPIO_NUM_19
#define RED_WALK_TIME_MS 5000
#define RED_CLEAR_TIME_MS 3000
#define GREEN_TIME_MS 10000
#define YELLOW_TIME_MS 2000
#define MIN_GREEN_MS 2000 /* green always stays on at least this long */
#define LOOP_MS 10        /* time between passes of the loop */
typedef enum
{
    STATE_RED_WALK,
    STATE_RED_CLEAR,
    STATE_GREEN,
    STATE_YELLOW
} light_state_t;
static light_state_t state = STATE_RED_WALK;
static int elapsed_ms = 0;       /* time spent in the current state */
static bool ped_request = false; /* true after the button is pressed */
static void set_lights(int red, int yellow, int green, int walk)
{
    gpio_set_level(RED_PIN, red);
    gpio_set_level(YELLOW_PIN, yellow);
    gpio_set_level(GREEN_PIN, green);
    gpio_set_level(WALK_PIN, walk);
}
/* Move to a new state: set the LEDs and restart the state timer */
static void
enter_state(light_state_t new_state)
{
    state = new_state;
    elapsed_ms = 0;
    switch (new_state)
    {
    case STATE_RED_WALK:
        set_lights(1, 0, 0, 1);
        ped_request = false; /* pedestrians cross during red */
        printf("State: RED WALK\n");
        break;
    case STATE_RED_CLEAR:
        if ((elapsed_ms / 250) % 2 == 0)
        {
            if (gpio_get_level(WALK_PIN) == 1)
                set_lights(1, 0, 0, 0);
            else
                set_lights(1, 0, 0, 1);
        }
        printf("State: RED CLEAR\n");
        break;
    case STATE_GREEN:
        set_lights(0, 0, 1, 0);
        printf("State: GREEN\n");
        break;
    case STATE_YELLOW:
        set_lights(0, 1, 0, 0);
        printf("State: YELLOW\n");
        break;
    }
}
void app_main(void)
{
    gpio_config_t out_cfg = {
        .pin_bit_mask = (1ULL << RED_PIN) | (1ULL << YELLOW_PIN) |
                        (1ULL << GREEN_PIN),
        .mode = GPIO_MODE_OUTPUT,
    };
    gpio_config(&out_cfg);
    gpio_config_t in_cfg = {
        .pin_bit_mask = (1ULL << BUTTON_PIN),
        .mode = GPIO_MODE_INPUT,
        .pull_up_en = GPIO_PULLUP_ENABLE,
    };
    gpio_config(&in_cfg);
    enter_state(STATE_RED_WALK); /* initial state */
    while (1)
    {
        /* 1. Read the input */
        if (gpio_get_level(BUTTON_PIN) == 0 && state != STATE_RED_CLEAR && !ped_request)
        {
            ped_request = true;
            printf("Pedestrian request received\n");
        }
        /* 2. Check the transition condition for the current state */
        switch (state)
        {
        case STATE_RED_WALK:
            if (elapsed_ms >= RED_WALK_TIME_MS)
            {
                enter_state(STATE_RED_CLEAR);
            }
            break;
        case STATE_RED_CLEAR:
            if (elapsed_ms >= RED_CLEAR_TIME_MS)
            {
                enter_state(STATE_GREEN);
            }
            break;
        case STATE_GREEN:
            if (elapsed_ms >= GREEN_TIME_MS)
            {
                enter_state(STATE_YELLOW);
            }
            else if (ped_request && elapsed_ms >= MIN_GREEN_MS)
            {
                printf("Ending green early for pedestrian\n");
                enter_state(STATE_YELLOW);
            }
            break;
        case STATE_YELLOW:
            if (elapsed_ms >= YELLOW_TIME_MS)
            {
                enter_state(STATE_RED_WALK);
            }
            break;
        default:
            enter_state(STATE_RED_WALK); /* recover from an unknown state */
            break;
        }
        /* 3. Wait a short time and update the state timer */
        vTaskDelay(pdMS_TO_TICKS(LOOP_MS));
        elapsed_ms += LOOP_MS;
    }
}