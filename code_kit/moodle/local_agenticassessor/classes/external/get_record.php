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

namespace local_agenticassessor\external;

use core_external\external_api;
use core_external\external_function_parameters;
use core_external\external_single_structure;
use core_external\external_value;
use local_agenticassessor\client;

class get_record extends external_api {
    public static function execute_parameters(): external_function_parameters {
        return new external_function_parameters([
            'cmid' => new external_value(PARAM_INT, 'Course module ID'),
            'userid' => new external_value(PARAM_INT, 'Student'),
        ]);
    }

    public static function execute(int $cmid, int $userid): array {
        $params = self::validate_parameters(self::execute_parameters(), compact('cmid', 'userid'));
        $context = \core\context\module::instance($params['cmid']);
        self::validate_context($context);
        require_capability('local/agenticassessor:viewrecords', $context);

        // In separate groups, a teacher may see only the students in their own groups.
        [$course, $cm] = get_course_and_cm_from_cmid($params['cmid']);
        if (!groups_user_groups_visible($course, $params['userid'], $cm)) {
            throw new \moodle_exception('notingroup', 'local_agenticassessor');
        }

        $path = '/records/' . client::site() . '/' . $params['cmid'] . '/' . client::pseudonym($params['userid']);
        return ['record' => json_encode(client::call('GET', $path))];
    }

    public static function execute_returns(): external_single_structure {
        return new external_single_structure(['record' => new external_value(PARAM_RAW, 'The conversation as JSON')]);
    }
}
