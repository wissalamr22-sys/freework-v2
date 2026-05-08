<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Model;

class Client extends Model
{
    protected $table = 'clients';

    protected $fillable = [
        'utilisateur_id',
        'note_moyenne',
    ];

    public function utilisateur()
    {
        return $this->belongsTo(Utilisateur::class, 'utilisateur_id');
    }

    public function demandes()
    {
        return $this->hasMany(Demande::class, 'client_id');
    }

    public function evaluations()
    {
        return $this->hasMany(Evaluation::class, 'client_id');
    }
}