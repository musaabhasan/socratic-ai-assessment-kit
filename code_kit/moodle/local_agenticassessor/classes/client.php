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

namespace local_agenticassessor;

use core\http_client;
use GuzzleHttp\Exception\GuzzleException;
use GuzzleHttp\RequestOptions;

/** The only place in the plugin that talks to the assessor service. */
class client {
    /**
     * A stable code for this user on this site. Only Moodle holds the key made at installation, so the service cannot
     * work out who the student is.
     */
    public static function pseudonym(int $userid): string {
        $key = get_config('local_agenticassessor', 'pseudonymkey');
        if (!$key) {
            throw new \moodle_exception('notconfigured', 'local_agenticassessor');
        }
        return hash_hmac('sha256', (string) $userid, $key);
    }

    public static function site(): string {
        global $CFG;
        return substr(hash('sha256', $CFG->siteidentifier), 0, 32);
    }

    public static function call(string $method, string $path, ?array $body = null): array {
        $endpoint = get_config('local_agenticassessor', 'endpoint');
        $token = get_config('local_agenticassessor', 'token');
        if (!$endpoint || !$token) {
            throw new \moodle_exception('notconfigured', 'local_agenticassessor');
        }
        $options = [
            RequestOptions::HEADERS => ['Authorization' => 'Bearer ' . $token],
            RequestOptions::TIMEOUT => 60,
            RequestOptions::HTTP_ERRORS => false,
        ];
        if ($body !== null) {
            $options[RequestOptions::JSON] = $body;
        }
        try {
            $response = \core\di::get(http_client::class)->request($method, rtrim($endpoint, '/') . $path, $options);
        } catch (GuzzleException $e) {
            throw new \moodle_exception('unavailable', 'local_agenticassessor');
        }
        $result = json_decode((string) $response->getBody(), true);
        if ($response->getStatusCode() !== 200 || !is_array($result)) {
            throw new \moodle_exception('unavailable', 'local_agenticassessor');
        }
        return $result;
    }
}
