<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Model;

class FreelancerSpecialite extends Model
{
    protected $table = 'freelancer_specialites';
    
    protected $fillable = [
        'freelancer_id', 'specialite_id',
    ];

    public function freelancer()
    {
        return $this->belongsTo(Freelancer::class);
    }

    public function specialite()
    {
        return $this->belongsTo(Specialite::class);
    }
}