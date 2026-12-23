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

namespace local_agenticassessor\privacy;

use core_privacy\local\metadata\collection;

/**
 * Declares what leaves Moodle.
 *
 * Export and deletion of the conversations held by the service are NOT implemented. Add the request interfaces, backed
 * by export and delete endpoints in the service, before using this plugin with real students.
 */
class provider implements \core_privacy\local\metadata\provider {
    #[\Override]
    public static function get_metadata(collection $collection): collection {
        return $collection->add_external_location_link('assessorservice', [
            'student' => 'privacy:metadata:assessorservice:student',
            'answer' => 'privacy:metadata:assessorservice:answer',
        ], 'privacy:metadata:assessorservice');
    }
}
