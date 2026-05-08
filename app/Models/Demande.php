<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Model;

class Demande extends Model
{
    protected $table = 'demandes';

    protected $fillable = [
        'client_id',
        'description',
        'date_publication',
        'deadline',
        'budget',
        'date_expiration',
        'statut',
    ];

    protected $casts = [
        'date_publication' => 'date',
        'deadline'         => 'date',
        'date_expiration'  => 'date',
    ];

    public function client()
    {
        return $this->belongsTo(Client::class, 'client_id');
    }

    public function propositions()
    {
        return $this->hasMany(Proposition::class, 'demande_id');
    }
}