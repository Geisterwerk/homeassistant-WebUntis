# WebUntis Setup & Installation

This page provides instructions to install and configure the WebUntis integration for Home Assistant.

---

## Installation

### HACS Installation

1. Install [HACS](https://github.com/custom-components/hacs) if you haven't already.
2. Open HACS and install the **WebUntis Integration**.
3. Restart Home Assistant.
4. Add the integration via the [Home Assistant UI](https://my.home-assistant.io/redirect/integrations/) or click [here](https://my.home-assistant.io/redirect/config_flow_start/?domain=webuntis).

### Manual Installation

1. Copy all files from `custom_components/webuntis/` to your Home Assistant config directory at `custom_components/webuntis/`.
2. Restart Home Assistant.
3. Add the integration via the [Home Assistant UI](https://my.home-assistant.io/redirect/integrations/) or click [here](https://my.home-assistant.io/redirect/config_flow_start/?domain=webuntis).


## Configuration via UI
Just follow the config flow. The integration uses the untis school search to search your school details based on a search term. You only need your username and your password.

---

### Username and Password

If you have no account, check whether your school offers a public timetable (see below). Otherwise you can ask the school administration to give you access.


---

### Without login (public timetable)

Some schools publish their timetable in WebUntis without login (a public timetable link). Choose **Without login (public timetable)** in the config flow, search your school and pick the class. No credentials are stored.

Only public data is available: the class timetable (calendar, sensors, lesson change events). Homework, exams, messages and personal timetables need a login. If the school has not enabled public access, the config flow shows an error.

---

### iServ or Office365 Login

Since v3.1.0 it is possible to login with iServ or Office365. You can select the QRCode login option in the config flow. You can find the QRCode/ credentials in the WebUntis webapp under **Your Name > Data access**.

---


### Timetable Source

Select from which source the integration should pull the data.

If the student or teacher is not found try

first name: `first name` `middle name` <br>
last name: `last name`

(This could vary from school to school)
