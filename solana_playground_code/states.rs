use anchor_lang::prelude::*;

#[account]
pub struct UserProfile {
    pub authority: Pubkey,  // The account that owns this user profile
    pub state: u8,          // The state of the profile (active, inactive, etc.)
    pub phone: String,      // Phone number associated with the profile
    pub time: String,       // Timestamp or other time-related data
}
