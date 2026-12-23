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

use core\http_client;
use core_ai\error\factory;
use core_ai\process_base;
use GuzzleHttp\Exception\GuzzleException;
use GuzzleHttp\RequestOptions;

/**
 * Sends one of Moodle's built-in text actions to the assessor service.
 *
 * Only query_ai_api() is implemented. The parent's process() applies the rate limits, so it must not be overridden.
 */
abstract class abstract_processor extends process_base {
    #[\Override]
    protected function query_ai_api(): array {
        $body = [
            'user' => $this->provider->generate_userid((string) $this->action->get_configuration('userid')),
            'instruction' => $this->action::get_system_instruction(),
            'prompt' => $this->action->get_configuration('prompttext'),
        ];
        try {
            $response = \core\di::get(http_client::class)->request('POST', $this->provider->get_service_url('/drafts'), [
                RequestOptions::JSON => $body,
                RequestOptions::HEADERS => ['Authorization' => 'Bearer ' . $this->provider->config['token']],
                RequestOptions::TIMEOUT => 30,
                RequestOptions::HTTP_ERRORS => false,
            ]);
        } catch (GuzzleException $e) {
            return factory::create(503, 'The service could not be reached')->get_error_details();
        }
        $result = json_decode((string) $response->getBody(), true);
        if ($response->getStatusCode() !== 200 || !is_string($result['text'] ?? null)) {
            return factory::create($response->getStatusCode() === 200 ? 502 : $response->getStatusCode(),
                'The service did not return a usable answer')->get_error_details();
        }
        return ['success' => true, 'generatedcontent' => $result['text'], 'model' => $result['model'] ?? null];
    }
}
