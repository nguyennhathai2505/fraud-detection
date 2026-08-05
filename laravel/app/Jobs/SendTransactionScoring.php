<?php

namespace App\Jobs;

use App\Models\Transaction;
use Illuminate\Bus\Queueable;
use Illuminate\Contracts\Queue\ShouldQueue;
use Illuminate\Foundation\Bus\Dispatchable;
use Illuminate\Queue\InteractsWithQueue;
use Illuminate\Queue\SerializesModels;
use PhpAmqpLib\Connection\AMQPStreamConnection;
use PhpAmqpLib\Message\AMQPMessage;

class SendTransactionScoring implements ShouldQueue
{
    use Dispatchable, InteractsWithQueue, Queueable, SerializesModels;

    public $transaction;

    public function __construct(Transaction $transaction)
    {
        $this->transaction = $transaction;
    }

    public function handle()
    {
        // Cập nhật trạng thái
        $this->transaction->queue_status = 'processing';
        $this->transaction->save();

        // Kết nối với heartbeat và timeout dài hơn
        $connection = new AMQPStreamConnection(
            env('RABBITMQ_HOST', '127.0.0.1'),
            env('RABBITMQ_PORT', 5672),
            env('RABBITMQ_LOGIN', 'guest'),
            env('RABBITMQ_PASSWORD', 'guest'),
            env('RABBITMQ_VHOST', '/'),
            false,                    // insist
            'AMQPLAIN',               // login_method
            null,                     // login_response
            'en_US',                  // locale
            3.0,                      // connection_timeout
            3.0,                      // read_write_timeout
            null,                     // context
            false,                    // keepalive
            intval(env('RABBITMQ_HEARTBEAT', 60)) // heartbeat
        );

        $channel = $connection->channel();
        $channel->queue_declare('scoring_queue', false, true, false, false);

        $payload = json_encode(['transaction_id' => $this->transaction->id]);
        $msg = new AMQPMessage($payload, [
            'delivery_mode' => AMQPMessage::DELIVERY_MODE_PERSISTENT
        ]);

        $channel->basic_publish($msg, '', 'scoring_queue');

        $channel->close();
        $connection->close();

        $this->transaction->queue_status = 'queued';
        $this->transaction->save();
    }
}