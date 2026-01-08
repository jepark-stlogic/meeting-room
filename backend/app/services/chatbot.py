import json
import re
from datetime import datetime, date, time, timedelta
from typing import Optional, List, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import and_
from openai import OpenAI
from ..config import get_settings
from ..models.room import Room
from ..models.reservation import Reservation
from ..models.user import User

settings = get_settings()


def get_openai_client():
    if not settings.openai_api_key:
        return None
    return OpenAI(api_key=settings.openai_api_key)


def get_available_rooms(db: Session, target_date: date, start_time: time, end_time: time, min_capacity: int = None) -> List[Room]:
    """Get rooms that are available for the given time slot"""
    query = db.query(Room)
    
    if min_capacity:
        query = query.filter(Room.capacity >= min_capacity)
    
    rooms = query.all()
    available_rooms = []
    
    for room in rooms:
        # Check if there's any overlapping reservation
        overlapping = db.query(Reservation).filter(
            and_(
                Reservation.room_id == room.id,
                Reservation.date == target_date,
                Reservation.start_time < end_time,
                Reservation.end_time > start_time
            )
        ).first()
        
        if not overlapping:
            available_rooms.append(room)
    
    return available_rooms


def get_room_schedule(db: Session, room_id: int, target_date: date) -> List[Dict]:
    """Get all reservations for a room on a specific date"""
    reservations = db.query(Reservation).filter(
        and_(
            Reservation.room_id == room_id,
            Reservation.date == target_date
        )
    ).order_by(Reservation.start_time).all()
    
    return [
        {
            "start_time": r.start_time.strftime("%H:%M"),
            "end_time": r.end_time.strftime("%H:%M"),
            "user": r.user.username if r.user else "Unknown"
        }
        for r in reservations
    ]


def create_reservation_via_chat(
    db: Session, 
    user: User, 
    room_id: int, 
    target_date: date, 
    start_time: time, 
    end_time: time
) -> Dict[str, Any]:
    """Create a reservation and return result"""
    room = db.query(Room).filter(Room.id == room_id).first()
    if not room:
        return {"success": False, "error": "회의실을 찾을 수 없습니다."}
    
    # Check for overlapping
    overlapping = db.query(Reservation).filter(
        and_(
            Reservation.room_id == room_id,
            Reservation.date == target_date,
            Reservation.start_time < end_time,
            Reservation.end_time > start_time
        )
    ).first()
    
    if overlapping:
        return {"success": False, "error": "해당 시간에 이미 예약이 있습니다."}
    
    reservation = Reservation(
        room_id=room_id,
        user_id=user.id,
        date=target_date,
        start_time=start_time,
        end_time=end_time
    )
    db.add(reservation)
    db.commit()
    db.refresh(reservation)
    
    return {
        "success": True,
        "reservation": {
            "id": reservation.id,
            "room_name": room.name,
            "date": target_date.strftime("%Y-%m-%d"),
            "start_time": start_time.strftime("%H:%M"),
            "end_time": end_time.strftime("%H:%M")
        }
    }


def get_all_rooms_info(db: Session) -> List[Dict]:
    """Get all rooms with their info"""
    rooms = db.query(Room).all()
    return [
        {
            "id": r.id,
            "name": r.name,
            "capacity": r.capacity,
            "description": r.description
        }
        for r in rooms
    ]


def parse_date(date_str: str) -> Optional[date]:
    """Parse various date formats"""
    today = date.today()
    date_str = date_str.lower().strip()
    
    if date_str in ["오늘", "today"]:
        return today
    elif date_str in ["내일", "tomorrow"]:
        return today + timedelta(days=1)
    elif date_str in ["모레", "day after tomorrow"]:
        return today + timedelta(days=2)
    
    # Try parsing YYYY-MM-DD
    try:
        return datetime.strptime(date_str, "%Y-%m-%d").date()
    except:
        pass
    
    # Try parsing MM-DD
    try:
        parsed = datetime.strptime(date_str, "%m-%d")
        return parsed.replace(year=today.year).date()
    except:
        pass
    
    return None


def parse_time(time_str: str) -> Optional[time]:
    """Parse various time formats"""
    time_str = time_str.strip()
    
    # Handle Korean time expressions
    time_str = time_str.replace("시", ":").replace("분", "").replace(" ", "")
    
    # Add :00 if only hour is given
    if ":" not in time_str:
        time_str = time_str + ":00"
    
    try:
        return datetime.strptime(time_str, "%H:%M").time()
    except:
        pass
    
    return None


SYSTEM_PROMPT = """당신은 회의실 예약을 도와주는 AI 어시스턴트입니다.

사용자가 회의실 예약에 관한 질문이나 요청을 하면, 아래 함수들을 사용하여 응답하세요.

사용 가능한 함수:
1. check_availability - 특정 시간대에 사용 가능한 회의실 확인
2. get_room_schedule - 특정 회의실의 특정 날짜 예약 현황 확인
3. make_reservation - 회의실 예약하기
4. list_rooms - 모든 회의실 목록 보기

응답 시 항상 JSON 형식으로 함수 호출을 포함하세요:
{"function": "함수이름", "params": {파라미터들}}

일반 대화인 경우 함수 호출 없이 자연스럽게 응답하세요.

날짜/시간 표현:
- "오늘", "내일", "모레" 또는 "YYYY-MM-DD" 형식
- 시간은 "14:00" 또는 "14시" 형식

예시:
- 사용자: "내일 오후 2시에 5명이 회의할 수 있는 곳 있어?"
  응답: {"function": "check_availability", "params": {"date": "내일", "start_time": "14:00", "end_time": "15:00", "capacity": 5}}

- 사용자: "회의실 A 내일 예약 현황 알려줘"
  응답: {"function": "get_room_schedule", "params": {"room_name": "회의실 A", "date": "내일"}}

- 사용자: "회의실 A를 내일 2시부터 4시까지 예약해줘"
  응답: {"function": "make_reservation", "params": {"room_name": "회의실 A", "date": "내일", "start_time": "14:00", "end_time": "16:00"}}
"""


def process_chat_message(db: Session, user: User, message: str) -> str:
    """Process a chat message and return response"""
    client = get_openai_client()
    
    if not client:
        return process_without_llm(db, user, message)
    
    # Get context
    rooms_info = get_all_rooms_info(db)
    rooms_context = "\n".join([
        f"- {r['name']} (ID: {r['id']}, 수용인원: {r['capacity'] or '미설정'}명, 설명: {r['description'] or '없음'})"
        for r in rooms_info
    ])
    
    today_str = date.today().strftime("%Y-%m-%d")
    
    try:
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT + f"\n\n현재 날짜: {today_str}\n\n등록된 회의실:\n{rooms_context}"},
                {"role": "user", "content": message}
            ],
            temperature=0.7,
            max_tokens=500
        )
        
        ai_response = response.choices[0].message.content
        
        # Try to parse function call
        try:
            # Find JSON in response
            json_match = re.search(r'\{[^{}]*"function"[^{}]*\}', ai_response)
            if json_match:
                func_call = json.loads(json_match.group())
                return execute_function(db, user, func_call, rooms_info)
        except:
            pass
        
        return ai_response
        
    except Exception as e:
        return f"AI 서비스 오류: {str(e)}\n\n기본 명령어를 사용해주세요:\n- '회의실 목록' - 모든 회의실 보기\n- '예약 현황 [회의실명] [날짜]' - 예약 현황 보기"


def process_without_llm(db: Session, user: User, message: str) -> str:
    """Process message without LLM (simple keyword matching)"""
    message = message.lower().strip()
    rooms_info = get_all_rooms_info(db)
    
    if "회의실 목록" in message or "목록" in message:
        if not rooms_info:
            return "등록된 회의실이 없습니다."
        
        result = "📋 **등록된 회의실 목록**\n\n"
        for r in rooms_info:
            result += f"🚪 **{r['name']}**\n"
            if r['capacity']:
                result += f"   👥 수용인원: {r['capacity']}명\n"
            if r['description']:
                result += f"   📝 {r['description']}\n"
            result += "\n"
        return result
    
    if "예약 현황" in message or "스케줄" in message:
        # Try to find room name and date
        for room in rooms_info:
            if room['name'].lower() in message:
                target_date = date.today()
                if "내일" in message:
                    target_date = date.today() + timedelta(days=1)
                
                schedule = get_room_schedule(db, room['id'], target_date)
                
                if not schedule:
                    return f"📅 **{room['name']}** - {target_date.strftime('%Y-%m-%d')}\n\n예약이 없습니다. 모든 시간대 이용 가능합니다!"
                
                result = f"📅 **{room['name']}** - {target_date.strftime('%Y-%m-%d')}\n\n"
                for s in schedule:
                    result += f"⏰ {s['start_time']} - {s['end_time']} ({s['user']})\n"
                return result
        
        return "회의실 이름을 포함해서 다시 말씀해주세요.\n예: '회의실 A 예약 현황'"
    
    if "도움" in message or "help" in message:
        return """🤖 **회의실 예약 도우미**

사용 가능한 명령어:
• **회의실 목록** - 모든 회의실 보기
• **예약 현황 [회의실명]** - 오늘 예약 현황
• **예약 현황 [회의실명] 내일** - 내일 예약 현황

💡 OpenAI API 키가 설정되면 자연어로 대화할 수 있습니다:
• "내일 오후 2시에 5명 회의할 수 있는 곳 있어?"
• "회의실 A를 내일 3시부터 5시까지 예약해줘"
"""
    
    return """안녕하세요! 회의실 예약 도우미입니다. 🤖

다음과 같이 물어보세요:
• **회의실 목록** - 사용 가능한 회의실 보기
• **예약 현황 [회의실명]** - 예약 현황 확인
• **도움말** - 자세한 사용법

💡 Tip: OpenAI API 키를 설정하면 자연어로 대화할 수 있습니다!"""


def execute_function(db: Session, user: User, func_call: Dict, rooms_info: List[Dict]) -> str:
    """Execute the function call from AI response"""
    func_name = func_call.get("function")
    params = func_call.get("params", {})
    
    if func_name == "list_rooms":
        if not rooms_info:
            return "등록된 회의실이 없습니다."
        
        result = "📋 **등록된 회의실 목록**\n\n"
        for r in rooms_info:
            result += f"🚪 **{r['name']}**\n"
            if r['capacity']:
                result += f"   👥 수용인원: {r['capacity']}명\n"
            if r['description']:
                result += f"   📝 {r['description']}\n"
            result += "\n"
        return result
    
    elif func_name == "check_availability":
        target_date = parse_date(params.get("date", "오늘"))
        start_time = parse_time(params.get("start_time", "09:00"))
        end_time = parse_time(params.get("end_time", "10:00"))
        min_capacity = params.get("capacity")
        
        if not target_date or not start_time or not end_time:
            return "날짜나 시간을 이해하지 못했습니다. 다시 말씀해주세요."
        
        available = get_available_rooms(db, target_date, start_time, end_time, min_capacity)
        
        if not available:
            return f"😢 {target_date.strftime('%Y-%m-%d')} {start_time.strftime('%H:%M')}~{end_time.strftime('%H:%M')}에 " + \
                   (f"{min_capacity}명 이상 수용 가능한 " if min_capacity else "") + "회의실이 없습니다."
        
        result = f"✅ **사용 가능한 회의실** ({target_date.strftime('%Y-%m-%d')} {start_time.strftime('%H:%M')}~{end_time.strftime('%H:%M')})\n\n"
        for room in available:
            result += f"🚪 **{room.name}**"
            if room.capacity:
                result += f" (👥 {room.capacity}명)"
            result += "\n"
        
        result += "\n예약하시려면 '회의실명을 예약해줘'라고 말씀해주세요!"
        return result
    
    elif func_name == "get_room_schedule":
        room_name = params.get("room_name")
        target_date = parse_date(params.get("date", "오늘"))
        
        if not target_date:
            return "날짜를 이해하지 못했습니다."
        
        room = None
        for r in rooms_info:
            if r['name'].lower() == room_name.lower() or room_name.lower() in r['name'].lower():
                room = r
                break
        
        if not room:
            return f"'{room_name}' 회의실을 찾을 수 없습니다."
        
        schedule = get_room_schedule(db, room['id'], target_date)
        
        if not schedule:
            return f"📅 **{room['name']}** - {target_date.strftime('%Y-%m-%d')}\n\n✨ 예약이 없습니다! 09:00~18:00 모든 시간대 이용 가능합니다."
        
        result = f"📅 **{room['name']}** - {target_date.strftime('%Y-%m-%d')}\n\n"
        for s in schedule:
            result += f"⏰ {s['start_time']} - {s['end_time']} ({s['user']})\n"
        return result
    
    elif func_name == "make_reservation":
        room_name = params.get("room_name")
        target_date = parse_date(params.get("date", "오늘"))
        start_time = parse_time(params.get("start_time"))
        end_time = parse_time(params.get("end_time"))
        
        if not target_date or not start_time or not end_time:
            return "날짜나 시간을 이해하지 못했습니다. 다시 말씀해주세요."
        
        room = None
        for r in rooms_info:
            if r['name'].lower() == room_name.lower() or room_name.lower() in r['name'].lower():
                room = r
                break
        
        if not room:
            return f"'{room_name}' 회의실을 찾을 수 없습니다."
        
        result = create_reservation_via_chat(db, user, room['id'], target_date, start_time, end_time)
        
        if result['success']:
            res = result['reservation']
            return f"✅ **예약 완료!**\n\n🚪 회의실: {res['room_name']}\n📅 날짜: {res['date']}\n⏰ 시간: {res['start_time']} - {res['end_time']}"
        else:
            return f"❌ 예약 실패: {result['error']}"
    
    return "요청을 처리할 수 없습니다. 다시 시도해주세요."

