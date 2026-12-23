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

namespace aiprovider_agenticassessor;

use core_ai\hook\after_ai_provider_form_hook;

class hook_listener {
    public static function set_form_definition_for_aiprovider_agenticassessor(after_ai_provider_form_hook $hook): void {
        if ($hook->plugin !== 'aiprovider_agenticassessor') {
            return;
        }
        $mform = $hook->mform;
        $mform->addElement('text', 'endpoint', get_string('endpoint', 'aiprovider_agenticassessor'), ['size' => 75]);
        $mform->setType('endpoint', PARAM_URL);
        $mform->addRule('endpoint', get_string('required'), 'required', null, 'client');

        $mform->addElement('passwordunmask', 'token', get_string('token', 'aiprovider_agenticassessor'), ['size' => 75]);
        $mform->setType('token', PARAM_RAW_TRIMMED);
        $mform->addRule('token', get_string('required'), 'required', null, 'client');
    }
}

