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

class submit_answer extends external_api {
    public static function execute_parameters(): external_function_parameters {
        return new external_function_parameters([
            'cmid' => new external_value(PARAM_INT, 'Course module ID'),
            'task' => new external_value(PARAM_ALPHANUMEXT, 'Task name in the service'),
            'answerid' => new external_value(PARAM_ALPHANUMEXT, 'Made once by the browser and reused if it retries'),
            'answer' => new external_value(PARAM_RAW, 'What the student wrote'),
        ]);
    }

    public static function execute(int $cmid, string $task, string $answerid, string $answer): array {
        global $USER;
        $params = self::validate_parameters(self::execute_parameters(), compact('cmid', 'task', 'answerid', 'answer'));

        // Moodle decides who may answer. The service is never asked.
        $context = \core\context\module::instance($params['cmid']);
        self::validate_context($context);
        require_capability('local/agenticassessor:answer', $context);

        $reply = client::call('POST', '/answers', [
            'site' => client::site(),
            'activity' => (string) $params['cmid'],
            'student' => client::pseudonym((int) $USER->id),
            'task' => $params['task'],
            'answer_id' => $params['answerid'],
            'answer' => $params['answer'],
        ]);
        return ['message' => $reply['message'], 'level' => $reply['level'], 'status' => $reply['status']];
    }

    public static function execute_returns(): external_single_structure {
        return new external_single_structure([
            'message' => new external_value(PARAM_RAW, 'Reply to show as plain text, never as HTML'),
            'level' => new external_value(PARAM_INT, 'Level of the hint ladder'),
            'status' => new external_value(PARAM_ALPHAEXT, 'in_progress, reflection, complete or handed_over'),
        ]);
    }
}
