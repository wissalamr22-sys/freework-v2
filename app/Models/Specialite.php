<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Model;

class Specialite extends Model
{
    protected $table = 'specialites';

    protected $fillable = [
        'nom',
    ];

    public function freelancers()
    {
        return $this->belongsToMany(
            Freelancer::class,
            'freelancer_specialites',
            'specialite_id',
            'freelancer_id'
        );
    }
}