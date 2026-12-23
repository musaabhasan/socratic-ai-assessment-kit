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

$functions = [
    'local_agenticassessor_submit_answer' => [
        'classname' => \local_agenticassessor\external\submit_answer::class,
        'description' => 'Send one answer to the assessor service and return its reply.',
        'type' => 'write',
        'ajax' => true,
        'capabilities' => 'local/agenticassessor:answer',
    ],
    'local_agenticassessor_get_record' => [
        'classname' => \local_agenticassessor\external\get_record::class,
        'description' => 'Return one student\'s conversation to a teacher.',
        'type' => 'read',
        'ajax' => true,
        'capabilities' => 'local/agenticassessor:viewrecords',
    ],
];
