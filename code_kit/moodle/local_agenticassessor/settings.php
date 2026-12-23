<?php
// Copyright (C) 2026 Musaab Hasan
//
// This program is free software: you can redistribute it and/or modify
// it under the terms of the GNU General Public License as published by
// the Free Software Foundation, either version 3 of the License, or
// (at your option) any later version.
//
// This program is distributed in the hope that it will be useful,
// but WITHOUT ANY WARRANTY; without even the implied warranty of
// MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
// GNU General Public License for more details.
//
// You should have received a copy of the GNU General Public License
// along with this program.  If not, see <https://www.gnu.org/licenses/>.

defined('MOODLE_INTERNAL') || die();

if ($hassiteconfig) {
    $settings = new admin_settingpage('local_agenticassessor', get_string('pluginname', 'local_agenticassessor'));
    $settings->add(new admin_setting_configtext('local_agenticassessor/endpoint',
        get_string('endpoint', 'local_agenticassessor'), '', '', PARAM_URL));
    $settings->add(new admin_setting_configpasswordunmask('local_agenticassessor/token',
        get_string('token', 'local_agenticassessor'), '', ''));
    $ADMIN->add('localplugins', $settings);
}
