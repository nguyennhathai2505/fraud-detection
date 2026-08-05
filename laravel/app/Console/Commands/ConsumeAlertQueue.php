<?php

namespace App\Console\Commands;

use Illuminate\Console\Command;
use PhpAmqpLib\Connection\AMQPStreamConnection;
use PhpAmqpLib\Message\AMQPMessage;
use PhpAmqpLib\Exception\AMQPConnectionClosedException;
use App\Models\Alert;

class ConsumeAlertQueue extends Command
{
    protected $signature = 'rabbitmq:consume-alert';
    protected $description = 'Consume alert_queue and create alerts in database';

    public function handle()
    {
        while (true) {
            try {
                $this->info('Connecting to RabbitMQ...');
                $connection = new AMQPStreamConnection(
                    env('RABBITMQ_HOST', '127.0.0.1'),
                    env('RABBITMQ_PORT', 5672),
                    env('RABBITMQ_LOGIN', 'guest'),
                    env('RABBITMQ_PASSWORD', 'guest'),
                    env('RABBITMQ_VHOST', '/'),
                    false,
                    'AMQPLAIN',
                    null,
                    'en_US',
                    10.0,               // connection_timeout
                    10.0,               // read_write_timeout
                    null,
                    false,
                    intval(env('RABBITMQ_HEARTBEAT', 60))
                );

                $channel = $connection->channel();
                $channel->queue_declare('alert_queue', false, true, false, false);

                $this->info('Listening to alert_queue...');

                $callback = function (AMQPMessage $msg) {
                    try{

                        $data = json_decode($msg->body, true);
                        $transactionId = $data['transaction_id'];
                        $score = $data['score'];
                        $prediction = $data['prediction'];
    
                        $level = 'low';
                        if ($score > 0.8) $level = 'high';
                        elseif ($score > 0.6) $level = 'medium';
    
                        Alert::create([
                            'transaction_id' => $transactionId,
                            'level' => $level,
                            'score' => $score,
                            'explanation' => null,
                        ]);
    
                        $this->info("Alert created for transaction {$transactionId}");
                        $msg->ack();
                    } catch (\Exception $e) {
                        $this->error('Error creating alert: ' . $e->getMessage());
                        $msg->nack();
                    }
                };

                $channel->basic_qos(null, 1, null);
                $channel->basic_consume('alert_queue', '', false, false, false, false, $callback);

                while ($channel->is_consuming()) {
                    $channel->wait();
                }

                $channel->close();
                $connection->close();
            } catch (AMQPConnectionClosedException $e) {
                $this->error('Connection lost: ' . $e->getMessage() . '. Reconnecting in 5 seconds...');
                sleep(5);
                continue;
            } catch (\Exception $e) {
                $this->error('Error: ' . $e->getMessage());
                $this->error('Reconnecting in 5 seconds...');
                sleep(5);
                continue;
            }
        }
    }
}