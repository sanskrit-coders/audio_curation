pub const DEFAULT_LENGTH_SECS: i32 = 600;

pub fn parse_length_secs(length_value: Option<&str>, default: i32) -> i32 {
    let Some(s) = length_value else {
        return default;
    };
    let s = s.trim();
    if s.is_empty() {
        return default;
    }
    // Try to parse as float seconds (e.g. "608.9")
    if !s.contains(':') {
        if let Ok(f) = s.parse::<f64>() {
            let v = f.floor() as i32;
            return if v < 0 { 0 } else { v };
        }
        return default;
    }
    // MM:SS or HH:MM:SS
    let parts: Vec<&str> = s.rsplitn(3, ':').collect();
    // rsplitn gives reversed order? "01:02:03" -> rsplitn(3,':') gives ["03","02","01"]
    if parts.is_empty() || parts[0].is_empty() {
        return default;
    }
    let sec = parts[0].parse::<f64>().unwrap_or(-1.0);
    if sec < 0.0 {
        return default;
    }
    let mut total = sec.floor() as i32;
    if parts.len() > 1 {
        if let Ok(m) = parts[1].parse::<i32>() {
            total += m * 60;
        } else {
            return default;
        }
    }
    if parts.len() > 2 {
        if let Ok(h) = parts[2].parse::<i32>() {
            total += h * 3600;
        } else {
            return default;
        }
    }
    if total < 0 { 0 } else { total }
}
