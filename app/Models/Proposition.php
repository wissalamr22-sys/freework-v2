<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Model;

class Proposition extends Model
{
    protected $table = 'propositions';

    protected $fillable = [
        'freelancer_id',
        'demande_id',
        'date_proposition',
        'accepted',
    ];

    protected $casts = [
        'date_proposition' => 'date',
        'accepted'         => 'boolean',
    ];

    public function freelancer()
    {
        return $this->belongsTo(Freelancer::class, 'freelancer_id');
    }

    public function demande()
    {
        return $this->belongsTo(Demande::class, 'demande_id');
    }
}